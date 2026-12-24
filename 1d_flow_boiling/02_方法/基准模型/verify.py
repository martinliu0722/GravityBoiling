"""Independent checks of the exported records and reruns with different starts."""
import json
from dataclasses import replace
import numpy as np
import pandas as pd
from run_baseline import OUT, extract
from physics import D,A,L,PropsSI,props,state,fanning
from baseline_model import solve,Case,bias,thermal_grid,Z,PORT
from numpy.testing import assert_allclose

def main():
    report={}
    def check(name,value,limit):
        v=float(np.max(np.abs(value)))
        assert np.isfinite(v) and v<=limit,(name,v,limit)
        report[name]=v

    summary=pd.read_csv(OUT/'summary.csv').set_index('case')
    channels=pd.read_csv(OUT/'channels.csv')
    configs=json.loads((OUT/'cases.json').read_text())
    assert len(configs)==len(summary)==39
    report['power_point_cases']=len(summary)
    for name,cfg in configs.items():
        c=Case(**cfg)
        rows=channels[channels.case==name]
        assert rows.channel.tolist()==list(range(1,49))
        assert_allclose(rows.flow_g_s.sum(),c.flow*1e3,rtol=1.e-9)
        assert_allclose(rows.heat_W.sum(),c.heat,atol=1.e-5,rtol=0)
        assert_allclose(rows.inlet_liquid_g_s+rows.inlet_vapor_g_s,rows.flow_g_s)
        assert_allclose(rows.dp_friction_Pa+rows.dp_acceleration_Pa,rows.dp_straight_Pa,atol=.005,rtol=0)
        dp=rows[['dp_in_port_Pa','dp_in_header_Pa','dp_entrance_Pa','dp_straight_Pa',
                 'dp_exit_Pa','dp_out_header_Pa','dp_out_port_Pa']].sum(axis=1)
        assert_allclose(dp,c.inlet-summary.loc[name,'pout_abs_Pa'],atol=.005,rtol=0)
        m=rows.flow_g_s.to_numpy()*.001
        b=bias(c,m)
        if c.g:
            assert_allclose(b[(Z+.031)*c.g<0].sum(),c.delta*c.flow*c.quality,atol=1e-12)
        assert_allclose(b.sum(),0.,atol=1e-12)
        assert np.all((c.quality+b/m>=0)&(c.quality+b/m<=1))
    for col,tol in [('mass_error_kg_s',1e-10),('energy_error_W',1e-5),
                    ('path_error_Pa',.005),('heat_cell_residual_W',1.e-6)]:
        check('max_'+col,summary[col],tol)
    for name in 'ABC':
        c=Case(**configs[name])
        field=pd.read_csv(OUT/f'{name}_field.csv')
        assert len(field)==48*(c.n+2)
        q=field.heat_W.to_numpy().reshape(48,-1)
        h=field.enthalpy_J_kg.to_numpy().reshape(48,-1)
        m=channels.loc[channels.case==name,'flow_g_s'].to_numpy()[:,None]/1000
        check(name+'_axial_enthalpy_residual_W',m*np.diff(h)-.5*(q[:,1:]+q[:,:-1]),1e-7)
        pt=field.pressure_abs_Pa.to_numpy()
        hv=field.enthalpy_J_kg.to_numpy()
        exact=PropsSI('T','P',pt,'H',hv,'R134a')
        check(name+'_T_lookup_error_K',field.fluid_C+273.15-exact,.005)
        area=thermal_grid(c.n)[1]
        assert_allclose(area.sum(),.04216)
        tw=field.wall_C.to_numpy().reshape(48,-1)
        wallerr=thermal_grid(c.n)[2]@tw.ravel()+q.ravel()-c.heat*area.ravel()/area.sum()
        check(name+'_wall_balance_W',wallerr,1e-6)
        # Verify that dryout / overheating are distinct in the reported cases.
        assert 0<summary.loc[name,'superheated_channels']<summary.loc[name,'dry_channels']<=48

    sat=props(480000.)
    G=.015/48/A
    dp=2*fanning(G*D/sat[3],.9/1.6)*G**2*L/(sat[2]*D)
    check('rectangular_duct_dp_deviation_from_594_Pa',dp-594,3.)
    c=Case(n=80,heat=0.)
    cold=solve(c)
    check('adiabatic_enthalpy_change_J_kg',cold['hreturn']-cold['hin'],1e-6)
    report['adiabatic_plate_dp_Pa']=c.inlet-cold['pout']
    # A cold-flow pressure/flow start instead of the default equal-flow start.
    seed=cold['y'].copy().reshape(48,-1)
    seed[:,c.n+2:]=1.
    warm=solve(replace(c,heat=1056.8),seed.ravel())
    other=extract(warm)[0]
    check('alternate_start_peak_K',other['max_wall_C']-summary.loc['B','max_wall_C'],.01)
    check('alternate_start_dp_Pa',other['dp_plate_Pa']-summary.loc['B','dp_plate_Pa'],.01)
    bracket=pd.read_csv(OUT/'onset.csv')
    for key in ('A','B'):
        coarse,ref,fine=[summary.loc[k] for k in (key+'_40',key,key+'_160')]
        bounds=bracket[bracket.g==ref.g_m_s2].sort_values('n')
        assert len(bounds)==3 and np.all(bounds.dry_W-bounds.wet_W<.51)
        mids=(bounds.dry_W+bounds.wet_W).values/2
        check(key+'_80_to_160_peak_K',fine.max_wall_C-ref.max_wall_C,.5)
        check(key+'_80_to_160_threshold_fraction',mids[1]/mids[2]-1,.01)
    report['status']='PASS'
    print(json.dumps(report,indent=2))
    (OUT/'checks.json').write_text(json.dumps(report,indent=2),encoding='utf8')

if __name__=='__main__':
    main()
