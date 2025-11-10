"""
CapCut Activation Script
A tool for managing CapCut Pro features.

Author: omsincode
"""

import ctypes
import os
import shutil
import sys
import time

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.prompt import Prompt
    from rich.text import Text
    import psutil
except ImportError:
    print("Required libraries are not installed. Please run: pip install rich psutil")
    sys.exit(1)

console = Console()


class CapCutManager:
    """Manages CapCut processes and DLL patching operations."""
    
    def __init__(self):
        self.console = console
        
    @staticmethod
    def get_process_by_name(process_name):
        """Find all processes with a given name.
        
        Args:
            process_name (str): Name of the process to find
            
        Returns:
            list: List of process IDs
        """
        pids = []
        for proc in psutil.process_iter(['pid', 'name']):
            if proc.info['name'] == process_name:
                pids.append(proc.info['pid'])
        return pids

    @staticmethod
    def terminate_process(pid):
        """Forcefully terminate a process by its PID.
        
        Args:
            pid (int): Process ID to terminate
        """
        try:
            process = psutil.Process(pid)
            process.terminate()
            process.wait()
        except psutil.NoSuchProcess:
            pass  # Process already terminated

    @staticmethod
    def get_exe_path_from_pid(pid):
        """Get the full path of the executable for a given PID.
        
        Args:
            pid (int): Process ID
            
        Returns:
            str or None: Full path to executable or None if not found
        """
        try:
            return psutil.Process(pid).exe()
        except psutil.NoSuchProcess:
            return None

    @staticmethod
    def binary_replace(data, old_bytes, new_bytes):
        """Replace all occurrences of old_bytes with new_bytes in a byte string.
        
        Args:
            data (bytes): Original data
            old_bytes (bytes): Bytes to replace
            new_bytes (bytes): Replacement bytes
            
        Returns:
            bytes: Modified data
        """
        return data.replace(old_bytes, new_bytes)

    def patch_dll(self, dll_path, toggle):
        """Patches the VECreator.dll file.
        
        Args:
            dll_path (str): Path to the DLL file
            toggle (str): 'on' to enable Pro features, 'off' to disable
        """
        try:
            on_path = f"{dll_path}_On.dll"
            off_path = f"{dll_path}_Off.dll"

            # Create backup files if they don't exist
            if not (os.path.exists(on_path) and os.path.exists(off_path)):
                self.console.print("[yellow]Backup files not found. Creating them...[/yellow]")
                
                if not os.path.exists(dll_path):
                    self.console.print(f"[red]Error: {dll_path} not found![/red]")
                    return False

                with open(dll_path, 'rb') as f:
                    original_content = f.read()

                # Create cracked version
                self.console.print("[cyan]Creating Pro version backup...[/cyan]")
                on_content = self.binary_replace(
                    original_content, 
                    b'\x00vip_entrance\x00', 
                    b'\x00pro_fortnite\x00'
                )
                with open(on_path, 'wb') as f:
                    f.write(on_content)

                # Create original version
                self.console.print("[cyan]Creating original version backup...[/cyan]")
                off_content = self.binary_replace(
                    original_content, 
                    b'\x00pro_fortnite\x00', 
                    b'\x00vip_entrance\x00'
                )
                with open(off_path, 'wb') as f:
                    f.write(off_content)

                self.console.print("[bold green]Backup files created successfully.[/bold green]")

            # Apply the selected version
            selected_file = on_path if toggle == "on" else off_path
            shutil.copyfile(selected_file, dll_path)
            self.console.print("[bold green]Changes applied successfully.[/bold green]")
            return True

        except Exception as e:
            self.console.print(f"[bold red]Error patching DLL: {e}[/bold red]")
            return False

    def close_capcut_instances(self, program_name):
        """Close all running CapCut instances and clean up files.
        
        Args:
            program_name (str): Name of the CapCut executable
            
        Returns:
            set: Set of DLL paths found
        """
        with self.console.status(
            "[bold yellow]Searching for CapCut instances...[/bold yellow]", 
            spinner="dots"
        ):
            capcut_pids = self.get_process_by_name(program_name)
            time.sleep(1)  # Visual effect

        if not capcut_pids:
            self.console.print("[yellow]No CapCut instances found.[/yellow]")
            return set()

        self.console.print(
            f"[yellow]Found {len(capcut_pids)} CapCut instance(s). Closing...[/yellow]"
        )
        
        dll_paths = set()
        
        for pid in capcut_pids:
            exe_path = self.get_exe_path_from_pid(pid)
            if exe_path:
                exe_dir = os.path.dirname(exe_path)
                dll_path = os.path.join(exe_dir, "VECreator.dll")
                watermark_dir = os.path.join(exe_dir, "Resources", "watermark")

                if os.path.exists(dll_path):
                    dll_paths.add(dll_path)

                # Remove watermark folder if it exists
                if os.path.isdir(watermark_dir):
                    try:
                        shutil.rmtree(watermark_dir)
                        self.console.print("[green]Watermark folder removed.[/green]")
                    except Exception as e:
                        self.console.print(f"[red]Failed to remove watermark folder: {e}[/red]")

            self.terminate_process(pid)

        # Wait for all instances to close
        with self.console.status(
            "[bold cyan]Waiting for processes to close...[/bold cyan]", 
            spinner="aesthetic"
        ):
            while self.get_process_by_name(program_name):
                time.sleep(0.1)
                
        self.console.print("[bold green]All CapCut instances closed.[/bold green]")
        return dll_paths


def main():
    """Main function for the CapCut Activation Script."""
    # Set console title
    ctypes.windll.kernel32.SetConsoleTitleW("CapCut Activation Script by omsincode")

    # ASCII art logo
    logo = r"""
_________               _________                       __     ____   ____________  
\_   ___ \_____  ______ \_   ___ \____________    ____ |  | __ \   \ /   /\_____  \ 
/    \  \/\__  \ \____ \/    \  \/\_  __ \__  \ _/ ___\|  |/ /  \   Y   /  /  ____/ 
\     \____/ __ \|  |_> >     \____|  | \// __ \\  \___|    <    \     /  /       \ 
 \______  (____  /   __/ \______  /|__|  (____  /\___  >__|_ \    \___/   \_______ \
        \/     \/|__|           \/            \/     \/     \/                    \/
"""
    logo_text = Text(logo, style="bold magenta", justify="center")
    subtitle = Text("By omsincode", style="cyan", justify="center")
    
    console.print(Panel(
        Text.assemble(logo_text, "\n", subtitle), 
        title="CapCut Activation Script", 
        border_style="green"
    ))

    # Initialize manager
    manager = CapCutManager()
    program_name = "CapCut.exe"
    
    # Close CapCut instances and get DLL paths
    dll_paths = manager.close_capcut_instances(program_name)

    if not dll_paths:
        console.print("[bold red]Could not find VECreator.dll in any CapCut installation.[/bold red]")
    else:
        # Ask user for preference
        toggle = Prompt.ask(
            "Enable Pro features?", 
            choices=["on", "off"], 
            default="on"
        )

        # Patch each found DLL
        success_count = 0
        for dll_path in dll_paths:
            console.print(Panel(
                f"[yellow]Patching: {dll_path}[/yellow]", 
                border_style="blue"
            ))
            if manager.patch_dll(dll_path, toggle):
                success_count += 1

        if success_count > 0:
            console.print(f"\n[bold green]Successfully patched {success_count} DLL file(s).[/bold green]")
        else:
            console.print("\n[bold red]No files were successfully patched.[/bold red]")

    console.print("\n[bold green]Operation completed. Press Enter to exit.[/bold green]")
    input()


if __name__ == "__main__":
    main()
