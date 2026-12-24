import path from 'node:path';import fs from 'node:fs/promises';import {finalizePresentation} from 'file:///C:/Users/martin/.codex/plugins/cache/openai-primary-runtime/presentations/26.1221.11919/skills/presentations/container_tools/artifact_tool_utils.mjs';
const dir=path.resolve('..'),tools="C:\\Users\\martin\\.codex\\plugins\\cache\\openai-primary-runtime\\presentations\\26.1221.11919\\skills\\presentations\\container_tools";
try{let out=await finalizePresentation({workspaceDir:dir,candidatePath:path.resolve('equations.pptx'),finalPath:path.resolve('delivery','口琴管冷板的重力影响与局部热点风险_机理与实验对标版.pptx'),pythonExecutable:"C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1221-1159-0_26.1221.1159.0_x64__3k8sg7r9htsxt\\dependencies\\python\\python.exe",integrityValidatorPath:path.join(tools,'inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(tools,'inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry'],explicitTotalSlideCount:24,requiredNativeChartOwnerSlides:[3,9,11,14,15,16,17,22,23,24],requiredEmbeddedWorkbookChartOwnerSlides:[3,9,11,14,15,16,17,22,23,24],fontPolicy:{basis:'design',families:['Microsoft YaHei']},verifyArtifactToolImport:true,receiptPath:path.resolve('verified.json')});console.log('finalized')}catch(e){console.log(e.stack.slice(0,3000));process.exitCode=1}





