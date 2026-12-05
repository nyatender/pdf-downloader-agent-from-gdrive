
## Requirement:

here is the updated version of requirement:

I want to build an AI agent capable of automating document retrieval from a Google Drive source. Given a Google Drive link to an .rtf file containing a list of PDF URLs, the agent should parse the file, sequentially navigate to each link, download the corresponding PDF document, and save all retrieved files into a specified destination folder. There is no other media or file only links in .rtf file.

## Workflow:

With this updated requirement, the problem is much simpler. You don't need a general-purpose browser agent or a complex multi-agent architecture.

I recommend building a **Python-based AI-assisted document downloader** with Playwright for browser interaction.

Your workflow is now well-defined:

1. Input: Google Drive link to an `.rtf` file.
2. Download the RTF file.
3. Extract all hyperlinks from the RTF document.
4. Each hyperlink points to a PDF file.
5. Open each link in a browser.
6. Download the PDF.
7. Save all PDFs in the destination folder.

## **Proposed workflow**

**Google Drive RTF link**

**RTF Download Service**

Download RTF using Google Drive API

**Hyperlink Extraction**

Extract PDF URLs from RTF

**PDF Download Worker**

Open links using Playwright and download PDFs

**Destination folder**

All downloaded PDF documents

## **1. Recommended technology stack**

| Layer               | Technology                                     | Reason                           |
| ------------------- | ---------------------------------------------- | -------------------------------- |
| Orchestration       | Python                                         | Main workflow                    |
| Google Drive access | Google Drive API                               | Download the RTF file            |
| RTF parsing         | Python RTF parser / custom hyperlink extractor | Extract embedded PDF URLs        |
| Browser automation  | Playwright                                     | Handle redirects and PDF pages   |
| HTTP downloads      | Requests / HTTPX                               | Efficient PDF downloading        |
| Job tracking        | SQLite                                         | Track downloaded and failed URLs |
| Logging             | Python logging                                 | Monitor execution                |

### **Why not use an LLM for every step?**

The input is structured and predictable. An LLM is not needed to identify links or download PDFs.

I would design it as an agent workflow with deterministic tools:

- `GoogleDriveTool`
- `RtfParserTool`
- `LinkValidatorTool`
- `PdfDownloaderTool`
- `DownloadTrackerTool`

An LLM can optionally be used for error recovery or unusual link formats, but should not control the normal download process.

## **2. Important implementation detail: extracting links from RTF**

An RTF file can contain hyperlinks in a structure similar to:

```
{\field
  {\*\fldinst HYPERLINK "https://example.com/document.pdf"}
  {\fldrslt Download PDF}
}
```

You need to extract the actual URL (`fldinst`), not just the visible hyperlink text (`fldrslt`).

Your parser should:

1. Read the original RTF content.
2. Identify hyperlink fields.
3. Extract the URL from each hyperlink instruction.
4. Decode escaped characters.
5. Validate that the URL points to a PDF resource.
6. Remove duplicate URLs.

One important point: don't simply search for strings ending in `.pdf`. Some PDF links have query parameters or redirects, for example:

```
https://example.com/download?id=12345
```

The actual response may still be a PDF. Validate the response content type and PDF signature (`%PDF-`) rather than relying exclusively on the URL extension.

## **3. PDF download strategy**

I recommend a two-stage download mechanism.

**Stage 1: Direct HTTP download**

**HTTPX / Requests**

Follow redirects, inspect response headers and save PDF bytes.

Preferred method

**Stage 2: Browser fallback**

**Playwright**

Open links requiring browser navigation, cookies or JavaScript.

Fallback method

This is more efficient than opening every PDF in a browser.

For Playwright, capture the PDF response body or use the browser's download mechanism where applicable. Simply waiting for a download event will not work for every PDF because browsers often display PDFs inline.

## **4. Suggested project structure**

I would keep the project modular so that you can later add more automation capabilities.

```
pdf-downloader-agent-from-gdrive/
│
├── app/
│   ├── main.py
│   │
│   ├── agents/
│   │   └── download_orchestrator.py
│   │
│   ├── tools/
│   │   ├── google_drive_tool.py
│   │   ├── rtf_parser_tool.py
│   │   ├── link_validator_tool.py
│   │   └── pdf_downloader_tool.py
│   │
│   ├── services/
│   │   ├── download_manager.py
│   │   └── storage_service.py
│   │
│   └── persistence/
│       └── download_tracker.py
│
├── downloads/
├── logs/
├── credentials/
│
├── config.py
├── requirements.txt
└── README.md
```

### **Workflow orchestration**

The orchestrator would execute the following sequence:

```
def execute_download_job(drive_url, destination):    # 1. Download RTF from Google Drive    rtf_file = google_drive_tool.download(drive_url)    # 2. Extract hyperlinks    pdf_links = rtf_parser_tool.extract_links(rtf_file)    # 3. Validate and deduplicate    valid_links = link_validator_tool.validate(pdf_links)    # 4. Download each PDF    for link in valid_links:        if download_tracker.is_completed(link):            continue        try:            pdf_downloader_tool.download(                link,                destination            )            download_tracker.mark_completed(link)        except Exception as e:            download_tracker.mark_failed(link, str(e))    # 5. Generate report    return download_tracker.generate_report()
```

This is illustrative orchestration code; the individual tools will implement the actual authentication, parsing and downloading logic.

## **5. Additional considerations**

I would include these production requirements from the beginning:

| Requirement           | Implementation                          |
| --------------------- | --------------------------------------- |
| Duplicate downloads   | URL hash / file checksum                |
| Interrupted downloads | Resume where server supports HTTP Range |
| Multiple downloads    | ThreadPoolExecutor or asyncio           |
| Invalid links         | Record failure reason                   |
| File naming           | Original filename from HTTP headers     |
| Missing filenames     | Generate safe filename                  |
| Download verification | Check `%PDF-` signature                 |
| Download report       | CSV or JSON                             |
| Authentication        | OAuth or authorized browser session     |

Also, if a PDF is private, the downloader must have permission to access it. Browser automation should use an authorized session rather than attempting to bypass access restrictions.

## **6. My recommendation**

Start with a standalone Python application, not LangGraph or CrewAI.

Once the basic downloader works, you can introduce LangGraph if you want more sophisticated agent behavior, such as retries, conditional execution, and recovery from unusual links.

**One thing I would like to establish before writing the complete implementation:**

Are the PDF links inside the RTF file:

- **A.** Direct URLs to PDF files hosted on different websites.
- **B.** Google Drive shared links pointing to individual PDF files.
- **C.** A mixture of both.

This distinction affects the authentication and download implementation considerably.
