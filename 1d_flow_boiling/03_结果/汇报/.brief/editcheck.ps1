$ErrorActionPreference='Stop'
$src=(Get-ChildItem -LiteralPath delivery -Filter '*.pptx')[0].FullName
Copy-Item -LiteralPath $src -Destination 'edit-test.pptx' -Force
$pp=New-Object -ComObject PowerPoint.Application
$deck=$null
try{
 $deck=$pp.Presentations.Open((Resolve-Path 'edit-test.pptx').Path,0,0,0)
 $s=$deck.Slides.Item(6).Shapes.Item('W3EQ020')
 $t=$s.TextFrame2.TextRange
 Write-Output $t.Text
 $idx=$t.Text.IndexOf('48')
 if($idx -ge 0){$t.Characters($idx+1,2).Text='47'; Write-Output $s.TextFrame2.TextRange.Text}
 $deck.SaveCopyAs((Join-Path (Get-Location).Path 'roundtrip.pptx'),24)
 $deck.Saved=-1
}finally{if($deck){$deck.Close()};[void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($pp)}


