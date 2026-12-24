param([string]$file='draft.pptx',[string]$prefix='p')
$ErrorActionPreference="Stop"
$pp=New-Object -ComObject PowerPoint.Application
$deck=$null
try{
 $deck=$pp.Presentations.Open((Resolve-Path $file).Path,-1,0,0)
 Write-Output $deck.Slides.Count
 foreach ($sl in $deck.Slides) { if($sl.SlideIndex -notin @(13,14,15,20,21)){continue}
  $sl.Export((Join-Path (Get-Location).Path ($prefix+$sl.SlideIndex+'.png')),'PNG',1280,720)
  foreach ($sh in $sl.Shapes) {
   if ($sh.HasTextFrame -and $sh.TextFrame.HasText) {
    $t=$sh.TextFrame2.TextRange
    if ($t.BoundWidth -gt ($sh.Width+4) -or $t.BoundHeight -gt ($sh.Height+4) -or $t.Font.Size -lt 14){Write-Output "$($sl.SlideIndex) $($sh.Name) $($t.Text) $($t.Font.Size) $($t.BoundWidth) $($sh.Width) $($t.BoundHeight) $($sh.Height)"}
   }
  }
 }
}finally{if($deck){$deck.Close()};[void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($pp)}

