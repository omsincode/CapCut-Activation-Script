"""
CapCut Activation Script
Created by: omsincode
Version: 2.0
"""

import ctypes
import shutil
import sys
import time
import logging
from pathlib import Path
from typing import List, Set, Optional

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.prompt import Prompt
    from rich.text import Text
    import psutil
except ImportError:
    print("Missing dependencies! Run: pip install rich psutil")
    sys.exit(1)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('capcut_activation.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

console = Console()

# Constants
CAPCUT_EXE = "CapCut.exe"
DLL_NAME = "VECreator.dll"
VIP_PATTERN = b'\x00vip_entrance\x00'
PRO_PATTERN = b'\x00pro_fortnite\x00'


def find_processes(name: str) -> List[int]:
    """Find all process IDs by name."""
    logger.info(f"Searching for process: {name}")
    pids = [p.info['pid'] for p in psutil.process_iter(['pid', 'name']) if p.info['name'] == name]
    logger.info(f"Found {len(pids)} process(es)")
    return pids


def kill_process(pid: int) -> bool:
    """Terminate process by PID."""
    try:
        proc = psutil.Process(pid)
        proc.terminate()
        proc.wait(timeout=5)
        logger.info(f"Process {pid} terminated")
        return True
    except Exception as e:
        logger.warning(f"Failed to kill process {pid}: {e}")
        return False


def get_exe_path(pid: int) -> Optional[str]:
    """Get executable path from PID."""
    try:
        return psutil.Process(pid).exe()
    except psutil.NoSuchProcess:
        return None


def show_banner() -> None:
    """Display welcome banner."""
    ctypes.windll.kernel32.SetConsoleTitleW("CapCut Activation Script - omsincode")
    title = Text("CapCut Activation Script", style="bold cyan", justify="center")
    subtitle = Text("by omsincode v2.0", style="bright_white", justify="center")
    console.print(Panel(Text.assemble(title, "\n", subtitle), border_style="green"))
    logger.info("Script started")


def cleanup_watermark(exe_dir: str) -> bool:
    """Remove watermark folder."""
    watermark = Path(exe_dir) / "Resources" / "watermark"
    if watermark.exists():
        try:
            shutil.rmtree(watermark)
            console.print("[green]Watermark removed[/green]")
            logger.info(f"Watermark removed: {watermark}")
            return True
        except Exception as e:
            logger.error(f"Watermark cleanup failed: {e}")
    return False


def create_backups(dll_path: str) -> tuple:
    """Create DLL backup files."""
    pro_backup = f"{dll_path}_Pro.dll"
    orig_backup = f"{dll_path}_Original.dll"
    
    if Path(pro_backup).exists() and Path(orig_backup).exists():
        logger.info("Backup files already exist")
        return True, pro_backup, orig_backup
    
    if not Path(dll_path).exists():
        logger.error(f"DLL not found: {dll_path}")
        console.print(f"[red]DLL not found: {dll_path}[/red]")
        return False, "", ""
    
    try:
        console.print("[cyan]Creating backups...[/cyan]")
        logger.info("Creating backup files")
        
        with open(dll_path, 'rb') as f:
            data = f.read()
        
        # Pro version
        pro_data = data.replace(VIP_PATTERN, PRO_PATTERN)
        with open(pro_backup, 'wb') as f:
            f.write(pro_data)
        
        # Original version
        orig_data = data.replace(PRO_PATTERN, VIP_PATTERN)
        with open(orig_backup, 'wb') as f:
            f.write(orig_data)
        
        console.print("[green]Backups created[/green]")
        logger.info("Backup files created successfully")
        return True, pro_backup, orig_backup
        
    except Exception as e:
        logger.error(f"Backup creation failed: {e}")
        console.print(f"[red]Backup failed: {e}[/red]")
        return False, "", ""


def apply_patch(dll_path: str, use_pro: bool) -> bool:
    """Apply DLL patch."""
    logger.info(f"Applying patch: pro={use_pro}")
    success, pro_backup, orig_backup = create_backups(dll_path)
    
    if not success:
        return False
    
    try:
        source = pro_backup if use_pro else orig_backup
        shutil.copyfile(source, dll_path)
        mode = "Pro" if use_pro else "Original"
        console.print(f"[bold green]{mode} version applied[/bold green]")
        logger.info(f"{mode} version applied successfully")
        return True
    except Exception as e:
        logger.error(f"Patch failed: {e}")
        console.print(f"[red]Patch failed: {e}[/red]")
        return False


def close_capcut() -> Set[str]:
    """Find and close all CapCut instances."""
    with console.status("[yellow]Searching for CapCut...[/yellow]", spinner="dots"):
        pids = find_processes(CAPCUT_EXE)
        time.sleep(1)
    
    if not pids:
        console.print("[yellow]No CapCut instances running[/yellow]")
        logger.info("No CapCut instances found")
        return set()
    
    console.print(f"[yellow]Found {len(pids)} instance(s), closing...[/yellow]")
    dll_paths = set()
    
    for pid in pids:
        exe_path = get_exe_path(pid)
        if exe_path:
            exe_dir = Path(exe_path).parent
            dll = exe_dir / DLL_NAME
            
            if dll.exists():
                dll_paths.add(str(dll))
                logger.info(f"Found DLL: {dll}")
            
            cleanup_watermark(str(exe_dir))
        
        kill_process(pid)
    
    # Wait for complete shutdown
    with console.status("[cyan]Waiting for shutdown...[/cyan]", spinner="aesthetic"):
        while find_processes(CAPCUT_EXE):
            time.sleep(0.2)
    
    console.print("[green]All instances closed[/green]")
    logger.info("All CapCut instances closed")
    return dll_paths


def main() -> None:
    """Main execution function."""
    show_banner()
    
    # Close CapCut and find DLLs
    dll_paths = close_capcut()
    
    if not dll_paths:
        console.print("[red]No CapCut installations found[/red]")
        logger.warning("No installations found")
    else:
        console.print(f"[green]Found {len(dll_paths)} installation(s)[/green]")
        
        # Get user choice
        choice = Prompt.ask(
            "[cyan]Select mode[/cyan]",
            choices=["pro", "original"],
            default="pro"
        )
        
        use_pro = (choice == "pro")
        mode_text = "Pro Features" if use_pro else "Original Version"
        logger.info(f"User selected: {mode_text}")
        
        console.print(f"\n[yellow]Applying {mode_text}...[/yellow]")
        
        # Process each DLL
        success = 0
        for dll_path in dll_paths:
            console.print(Panel(
                f"Processing: {Path(dll_path).parent.name}",
                border_style="blue"
            ))
            if apply_patch(dll_path, use_pro):
                success += 1
        
        # Show results
        if success > 0:
            console.print(f"\n[bold green]Successfully processed {success} installation(s)[/bold green]")
            logger.info(f"Success: {success}/{len(dll_paths)} installations")
        else:
            console.print("\n[red]No installations were processed[/red]")
            logger.error("All patches failed")
    
    console.print("\n[green]Operation completed. Press Enter to exit...[/green]")
    input()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n[yellow]Cancelled by user[/yellow]")
        logger.info("Operation cancelled by user")
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        logger.exception("Unexpected error occurred")
