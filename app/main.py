"""Main entry point for PDF Downloader Agent"""
import argparse
import sys
from pathlib import Path

from loguru import logger
from rich.console import Console

from app.config import DOWNLOAD_FOLDER, LOG_FOLDER, LOG_LEVEL, LOG_FORMAT
from app.agents.download_orchestrator import DownloadOrchestrator


def setup_logging(verbose: bool = False):
    """Setup logging configuration"""
    # Remove default logger
    logger.remove()
    
    # Add console logger
    log_level = "DEBUG" if verbose else LOG_LEVEL
    logger.add(
        sys.stderr,
        format=LOG_FORMAT,
        level=log_level,
        colorize=True
    )
    
    # Add file logger
    log_file = LOG_FOLDER / "pdf_downloader.log"
    logger.add(
        log_file,
        format=LOG_FORMAT,
        level="DEBUG",
        rotation="10 MB",
        retention="7 days",
        compression="zip"
    )
    
    logger.info(f"Logging to: {log_file}")


def main():
    """Main application entry point"""
    console = Console()
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description="PDF Downloader Agent - Download PDFs from links in an RTF file"
    )
    
    parser.add_argument(
        '--drive-url',
        required=True,
        help='Google Drive URL to RTF file containing PDF links'
    )
    
    parser.add_argument(
        '--destination',
        default=str(DOWNLOAD_FOLDER),
        help=f'Destination folder for downloaded PDFs (default: {DOWNLOAD_FOLDER})'
    )
    
    parser.add_argument(
        '--resume',
        action='store_true',
        help='Resume from previous run (skip already downloaded files)'
    )
    
    parser.add_argument(
        '--retry-failed',
        action='store_true',
        help='Retry previously failed downloads'
    )
    
    parser.add_argument(
        '--report-only',
        action='store_true',
        help='Generate report only without downloading'
    )
    
    parser.add_argument(
        '--no-context',
        action='store_true',
        help='Do not use context names from RTF (use default filenames)'
    )
    
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    
    parser.add_argument(
        '--clear-db',
        action='store_true',
        help='Clear download database before starting'
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.verbose)
    
    # Create destination folder
    destination = Path(args.destination)
    destination.mkdir(parents=True, exist_ok=True)
    
    # Initialize orchestrator
    orchestrator = DownloadOrchestrator()
    
    try:
        # Clear database if requested
        if args.clear_db:
            console.print("[yellow]Clearing download database...[/yellow]")
            orchestrator.download_tracker.clear_all()
            logger.info("Database cleared")
        
        # Report only mode
        if args.report_only:
            console.print("\n[bold cyan]Download Report[/bold cyan]")
            report = orchestrator.get_report()
            console.print(report)
            return
        
        # Retry failed downloads
        if args.retry_failed:
            console.print("\n[bold yellow]Retrying Failed Downloads[/bold yellow]")
            orchestrator.retry_failed(destination)
            return
        
        # Execute main workflow
        console.print(f"\n[bold green]PDF Downloader Agent[/bold green]")
        console.print(f"RTF URL: {args.drive_url}")
        console.print(f"Destination: {destination}")
        console.print(f"Resume mode: {args.resume}")
        
        result = orchestrator.execute(
            rtf_drive_url=args.drive_url,
            destination=destination,
            resume=args.resume,
            use_context_names=not args.no_context
        )
        
        # Print summary
        if result['status'] == 'completed':
            stats = result['statistics']
            console.print(f"\n[bold green]✓ Success![/bold green]")
            console.print(f"Total: {stats['total']} | Completed: {stats['completed']} | Failed: {stats['failed']}")
            
            if stats['failed'] > 0:
                console.print(f"\n[yellow]💡 Tip: Run with --retry-failed to retry failed downloads[/yellow]")
        
        elif result['status'] == 'no_links':
            console.print(f"\n[yellow]⚠ No PDF links found in RTF file[/yellow]")
        
        else:
            console.print(f"\n[red]✗ Workflow failed[/red]")
    
    except KeyboardInterrupt:
        console.print("\n[yellow]Download interrupted by user[/yellow]")
        logger.warning("User interrupted the download")
        sys.exit(1)
    
    except Exception as e:
        console.print(f"\n[red]✗ Error: {str(e)}[/red]")
        logger.exception("Application error")
        sys.exit(1)


if __name__ == "__main__":
    main()
