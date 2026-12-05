$ErrorActionPreference = 'Stop'

$docxPath = Join-Path $PSScriptRoot 'BAO_CAO_TONG_NHOM16_CHUDE05.docx'
$pdfPath = Join-Path $PSScriptRoot 'BAO_CAO_TONG_NHOM16_CHUDE05.pdf'
$framePath = Join-Path $PSScriptRoot 'assets\cover_frame_reference.png'
$qaDirectory = Join-Path (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent) 'tmp\bao_cao_tong_review_20261205'

if (-not (Test-Path -LiteralPath $docxPath)) { throw 'Build the group DOCX first.' }
if (-not (Test-Path -LiteralPath $framePath)) { throw 'The retained cover frame is missing.' }
New-Item -ItemType Directory -Path $qaDirectory -Force | Out-Null
$word = $null
$document = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.ScreenUpdating = $false
    $word.DisplayAlerts = 0
    $document = $word.Documents.Open($docxPath, $false, $false, $false)
    $exists = $false
    foreach ($shape in $document.Shapes) {
        if ($shape.Name -eq 'Group16-Cover-Frame') { $exists = $true }
    }
    if (-not $exists) {
        $frame = $document.Shapes.AddPicture($framePath, $false, $true, 0, 0,
            $document.Sections.Item(1).PageSetup.PageWidth,
            $document.Sections.Item(1).PageSetup.PageHeight,
            $document.Range(0, 0))
        $frame.Name = 'Group16-Cover-Frame'
        $frame.AlternativeText = 'Retained institutional report cover frame'
        $frame.RelativeHorizontalPosition = 1
        $frame.RelativeVerticalPosition = 1
        $frame.WrapFormat.Type = 5
        $frame.Left = 0
        $frame.Top = 0
        $frame.ZOrder(5)
    }
    $document.Fields.Update() | Out-Null
    if ($document.TablesOfContents.Count -lt 3) {
        throw 'The content, figure and table index fields were not recognized.'
    }
    foreach ($toc in $document.TablesOfContents) { $toc.Update() }
    foreach ($styleId in @(-20, -21)) {
        $tocStyle = $document.Styles.Item($styleId)
        $tocStyle.Font.Name = 'Times New Roman'
        $tocStyle.Font.Size = 13
        $tocStyle.Font.Color = 0
        $tocStyle.ParagraphFormat.SpaceBefore = 0
        $tocStyle.ParagraphFormat.SpaceAfter = 0
        $tocStyle.ParagraphFormat.LineSpacingRule = 0
        $tocStyle.ParagraphFormat.FirstLineIndent = 0
        $tocStyle.ParagraphFormat.LeftIndent = $(if ($styleId -eq -20) { 0 } else { 14 })
    }
    foreach ($table in $document.Tables) {
        $table.Borders.Enable = 1
        $table.Borders.OutsideLineStyle = 1
        $table.Borders.InsideLineStyle = 1
        $table.Borders.OutsideLineWidth = 6
        $table.Borders.InsideLineWidth = 6
        $table.Borders.OutsideColor = 0
        $table.Borders.InsideColor = 0
        # The builder emits the same explicit borders on every cell in OOXML.
    }
    $document.Repaginate()
    foreach ($toc in $document.TablesOfContents) { $toc.UpdatePageNumbers() }
    $document.Repaginate()
    $document.Save()
    $document.ExportAsFixedFormat($pdfPath, 17, $false, 0, 0, 1, 1, 0, $true, $true, 1, $true, $true, $false)
    $headings = @()
    foreach ($paragraph in $document.Paragraphs) {
        if ($paragraph.OutlineLevel -eq 1) {
            $headings += [pscustomobject]@{
                text = $paragraph.Range.Text.Trim()
                physical_page = $paragraph.Range.Information(3)
                printed_page = $paragraph.Range.Information(1)
            }
        }
    }
    $metadata = [pscustomobject]@{
        renderer = 'Microsoft Word native PDF export'
        word_version = $word.Version
        pages = $document.ComputeStatistics(2)
        sections = $document.Sections.Count
        toc_fields = $document.TablesOfContents.Count
        tables = $document.Tables.Count
        headings = $headings
    }
    $metadata | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $qaDirectory 'word_export.json') -Encoding UTF8
    Write-Output ('Pages: ' + $metadata.pages)
    Write-Output ('PDF: ' + $pdfPath)
}
finally {
    if ($null -ne $document) { $document.Close($false) }
    if ($null -ne $word) { $word.Quit() }
}
