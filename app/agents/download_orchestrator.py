"""Main orchestrator agent for the download workflow"""
from pathlib import Path
from typing import List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

from loguru import logger
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn

from app.config import MAX_CONCURRENT_DOWNLOADS
from app.tools.google_drive_tool import GoogleDriveTool
from app.tools.rtf_parser_tool import RtfParserTool
from app.tools.pdf_downloader_tool import PdfDownloaderTool
from app.persistence.download_tracker import DownloadTracker


class DownloadOrchestrator:
    """Orchestrate the entire download workflow"""

    def __init__(self):
        self.google_drive_tool = GoogleDriveTool()
        self.rtf_parser_tool = RtfParserTool()
        self.pdf_downloader_tool = PdfDownloaderTool()
        self.download_tracker = DownloadTracker()
        self.console = Console()

    def execute(
        self,
        rtf_drive_url: str,
        destination: Path,
        resume: bool = False,
        use_context_names: bool = True
    ) -> dict:
        """
        Execute the complete download workflow.

        Steps:
            1. Download RTF file from Google Drive
            2. Extract PDF links from RTF
            3. Add links to download tracker
            4. Download all PDFs concurrently
            5. Generate and return report
        """
        logger.info("=" * 60)
        logger.info("Starting PDF Download Orchestrator")
        logger.info("=" * 60)

        # Step 1
        self.console.print("\n[bold cyan]Step 1:[/bold cyan] Downloading RTF file from Google Drive...")
        rtf_file_path = self._download_rtf_file(rtf_drive_url, destination)

        # Step 2
        self.console.print("\n[bold cyan]Step 2:[/bold cyan] Extracting PDF links from RTF file...")
        pdf_links_data = self._extract_pdf_links(rtf_file_path, use_context_names)

        if not pdf_links_data:
            logger.warning("No PDF links found in RTF file")
            return {"status": "no_links", "message": "No PDF links found"}

        # Step 3
        if not resume:
            self.console.print("\n[bold cyan]Step 3:[/bold cyan] Adding links to download queue...")
            self._add_links_to_tracker(pdf_links_data)
        else:
            self.console.print("\n[bold cyan]Step 3:[/bold cyan] Resuming from previous run...")

        # Step 4
        self.console.print("\n[bold cyan]Step 4:[/bold cyan] Downloading PDFs...")
        self._download_all_pdfs(destination)

        # Step 5
        self.console.print("\n[bold green]Download Complete![/bold green]")
        report = self.download_tracker.generate_report()
        self.console.print(report)
        stats = self.download_tracker.get_statistics()

        return {"status": "completed", "statistics": stats, "report": report}

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _download_rtf_file(self, rtf_drive_url: str, destination: Path) -> Path:
        rtf_file_path = self.google_drive_tool.download_rtf_from_url(rtf_drive_url, destination)
        logger.success(f"RTF file downloaded: {rtf_file_path}")
        return rtf_file_path

    def _extract_pdf_links(self, rtf_file_path: Path, use_context_names: bool) -> List[dict]:
        if use_context_names:
            try:
                links_data = self.rtf_parser_tool.extract_link_with_context(rtf_file_path)
                if links_data:
                    logger.success(f"Extracted {len(links_data)} links with context")
                    return links_data
            except Exception as e:
                logger.warning(f"Context extraction failed: {e}")

        # Fallback: simple extraction
        urls = self.rtf_parser_tool.extract_links(rtf_file_path)
        links_data = [{"url": url, "filename": None} for url in urls]
        logger.success(f"Extracted {len(links_data)} PDF links")
        return links_data

    def _add_links_to_tracker(self, pdf_links_data: List[dict]):
        for link_data in pdf_links_data:
            self.download_tracker.add_url(link_data["url"], link_data.get("filename"))
        logger.info(f"Added {len(pdf_links_data)} links to download tracker")

    def _download_all_pdfs(self, destination: Path):
        pending_urls = self.download_tracker.get_pending_urls()
        if not pending_urls:
            logger.info("No pending downloads")
            return

        total = len(pending_urls)
        logger.info(f"Starting download of {total} PDFs...")

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            console=self.console,
        ) as progress:
            task = progress.add_task("[cyan]Downloading PDFs...", total=total)

            with ThreadPoolExecutor(max_workers=MAX_CONCURRENT_DOWNLOADS) as executor:
                future_to_url = {
                    executor.submit(
                        self._download_single_pdf,
                        url_data["url"],
                        url_data.get("filename"),
                        destination,
                    ): url_data
                    for url_data in pending_urls
                }

                for future in as_completed(future_to_url):
                    url_data = future_to_url[future]
                    try:
                        result = future.result()
                        if result["success"]:
                            progress.console.print(f"[green]✓[/green] {result['filename']}")
                        else:
                            progress.console.print(
                                f"[red]✗[/red] {url_data.get('filename', url_data['url'])} - {result['error']}"
                            )
                    except Exception as e:
                        progress.console.print(
                            f"[red]✗[/red] {url_data.get('filename', url_data['url'])} - {e}"
                        )
                    finally:
                        progress.advance(task)

    def _download_single_pdf(self, url: str, filename: Optional[str], destination: Path) -> dict:
        try:
            self.download_tracker.mark_in_progress(url)
            file_path = self.pdf_downloader_tool.download(url, destination, filename)
            self.download_tracker.mark_completed(url, file_path)
            return {"success": True, "url": url, "filename": file_path.name}
        except Exception as e:
            self.download_tracker.mark_failed(url, str(e))
            return {"success": False, "url": url, "error": str(e)}

    # ------------------------------------------------------------------
    # Public utilities
    # ------------------------------------------------------------------

    def retry_failed(self, destination: Path):
        """Retry all previously failed downloads."""
        count = self.download_tracker.reset_failed_urls()
        if count == 0:
            logger.info("No failed downloads to retry")
            return
        self._download_all_pdfs(destination)

    def get_report(self) -> str:
        return self.download_tracker.generate_report()
