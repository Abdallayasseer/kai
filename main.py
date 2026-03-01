import sys
import os
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from kai_brain import ask_kai

console = Console()

def main():
    # لو فيه أمر مباشر (CLI Mode)
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        console.print(f"[bold green]⚡ Executing:[/bold green] {query}")
        response = ask_kai(query)
        console.print(Markdown(response))
        return

    # وضع الشات (Interactive Mode)
    console.print(Panel.fit("[bold cyan]🤖 KAI v10 (Executor Edition)[/bold cyan]\n[dim]Ready for orders, Sir.[/dim]", border_style="cyan"))
    
    while True:
        try:
            query = console.input("[bold yellow]abdullah › [/bold yellow]")
            if query.lower() in ['exit', 'quit']:
                break
            
            with console.status("[bold green]Working...[/bold green]", spinner="dots"):
                response = ask_kai(query)
            
            console.print(Markdown(response))
            console.print("[dim]─" * 20 + "[/dim]")
            
        except KeyboardInterrupt:
            console.print("\n[bold red]Abort.[/bold red]")
            break
        except Exception as e:
            console.print(f"[bold red]Error:[/bold red] {e}")

if __name__ == "__main__":
    main()
