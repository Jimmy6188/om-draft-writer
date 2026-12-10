# convert_docx_pdf.ps1 — 用本机 Word COM 将 docx 转 PDF（Windows，需已安装 Word）
# 用法:  powershell -ExecutionPolicy Bypass -File convert_docx_pdf.ps1 <输入.docx> <输出.pdf>
# 说明:  SaveAs 格式码 17 = wdFormatPDF。若本机已有 win32com，也可用 python 替代。

param(
    [Parameter(Mandatory = $true)][string]$Src,
    [Parameter(Mandatory = $true)][string]$Dst
)

$src = [System.IO.Path]::GetFullPath($Src)
$dst = [System.IO.Path]::GetFullPath($Dst)
if (-not (Test-Path -LiteralPath $src)) {
    Write-Error "DOCX 不存在: $src"
    exit 1
}

$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $doc = $word.Documents.Open($src, $false, $true)
    $doc.SaveAs($dst, 17)
    $doc.Close($false)
    $f = Get-Item -LiteralPath $dst
    Write-Output ("PDF OK " + $f.Length + " bytes")
} finally {
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
}
