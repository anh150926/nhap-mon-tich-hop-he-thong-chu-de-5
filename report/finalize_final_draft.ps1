$ErrorActionPreference = 'Stop'

$docxPath = Join-Path $PSScriptRoot 'BAO_CAO_CHU_DE_5_FINAL_DRAFT.docx'
$pdfPath = Join-Path $PSScriptRoot 'BAO_CAO_CHU_DE_5_FINAL_DRAFT.pdf'
$framePath = Join-Path $PSScriptRoot 'assets\cover_frame_reference.png'

if (-not (Test-Path $docxPath)) {
    throw 'Build the FINAL01 DOCX before finalizing it.'
}
if (-not (Test-Path $framePath)) {
    throw 'The reference cover frame image is missing.'
}

$word = $null
$document = $null
$existingWordProcessIds = @(
    Get-Process -Name WINWORD -ErrorAction SilentlyContinue |
        ForEach-Object { $_.Id }
)
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $document = $word.Documents.Open($docxPath, $false, $false, $false)

    $frameExists = $false
    foreach ($shape in $document.Shapes) {
        if ($shape.Name -eq 'FINAL01-Cover-Frame') {
            $frameExists = $true
            break
        }
    }
    if (-not $frameExists) {
        $frame = $document.Shapes.AddPicture($framePath, $false, $true, 0, 0, 595, 842, $document.Range(0, 0))
        $frame.Name = 'FINAL01-Cover-Frame'
        $frame.AlternativeText = 'Khung trang bìa theo mẫu báo cáo'
        $frame.RelativeHorizontalPosition = 1
        $frame.RelativeVerticalPosition = 1
        $frame.WrapFormat.Type = 5
        $frame.Left = 0
        $frame.Top = 0
        $frame.ZOrder(5)
    }

    $document.Fields.Update() | Out-Null
    if ($document.TablesOfContents.Count -lt 1) {
        throw 'The Word document does not contain a real table of contents.'
    }
    foreach ($toc in $document.TablesOfContents) {
        $toc.Update()
    }
    $document.Fields.Update() | Out-Null
    $document.Repaginate()
    $pageCount = $document.ComputeStatistics(2)
    $document.Save()
    $document.ExportAsFixedFormat($pdfPath, 17)

    if (-not (Test-Path $pdfPath) -or (Get-Item $pdfPath).Length -lt 10000) {
        throw 'Word did not produce a valid-sized PDF.'
    }
    Write-Output "PDF: report/BAO_CAO_CHU_DE_5_FINAL_DRAFT.pdf"
    Write-Output "Pages: $pageCount"
}
finally {
    if ($null -ne $document) {
        try {
            $document.Close($false)
        }
        catch [System.Runtime.InteropServices.COMException] {
        }
    }
    if ($null -ne $word) {
        try {
            $word.Quit()
        }
        catch [System.Runtime.InteropServices.COMException] {
        }
    }
    $remainingWordProcesses = @(
        Get-Process -Name WINWORD -ErrorAction SilentlyContinue |
            Where-Object { $existingWordProcessIds -notcontains $_.Id }
    )
    if ($remainingWordProcesses.Count -gt 0) {
        $processIds = ($remainingWordProcesses | ForEach-Object { $_.Id }) -join ', '
        throw "Word did not close its automation process (PID: $processIds). Close it manually after checking the document."
    }
}
