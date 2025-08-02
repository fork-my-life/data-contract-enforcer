"""Main CLI application using Typer."""
import typer
from rich.console import Console
from rich import print as rprint

from .loader import ContractLoader
from .validator import DataContractValidator

app = typer.Typer(
    name="data-contract-enforcer",
    help="A CLI tool for validating data contracts"
)
console = Console()


@app.command()
def validate(
    contract: str = typer.Option(
        ..., 
        "--contract", "-c",
        help="Path to the data contract YAML file"
    ),
    source: str = typer.Option(
        ..., 
        "--source", "-s",
        help="Path to the data source (CSV file)"
    ),
    verbose: bool = typer.Option(
        False, 
        "--verbose", "-v",
        help="Enable verbose output"
    )
):
    """Validate data against a contract."""
    
    try:
        # Load contract
        if verbose:
            console.print(f"Loading contract from: {contract}")
        
        contract_loader = ContractLoader()
        data_contract = contract_loader.load_contract(contract)
        
        if verbose:
            console.print(f"Contract loaded: {data_contract.name} v{data_contract.version}")
        
        # Validate data
        if verbose:
            console.print(f"Validating data from: {source}")
        
        validator = DataContractValidator()
        result = validator.validate(data_contract, source)
        
        # Display results
        status_color = "green" if result.is_valid else "red"
        status_text = "✓ PASSED" if result.is_valid else "✗ FAILED"
        
        console.print(f"\n[{status_color}]{status_text}[/{status_color}] {result.contract_name}")
        console.print(f"Source: {result.source_path}")
        
        if verbose and result.summary:
            console.print(f"Rows: {result.summary.get('total_rows', 'N/A')}")
            console.print(f"Columns: {result.summary.get('total_columns', 'N/A')}")
        
        # Show errors
        if result.errors:
            console.print(f"\n[red]Errors ({len(result.errors)}):[/red]")
            for error in result.errors:
                console.print(f"  • {error}")
        
        # Show warnings
        if result.warnings:
            console.print(f"\n[yellow]Warnings ({len(result.warnings)}):[/yellow]")
            for warning in result.warnings:
                console.print(f"  • {warning}")
        
        # Exit with appropriate code
        if not result.is_valid:
            raise typer.Exit(code=1)
        
    except FileNotFoundError as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(code=1)
    except Exception as e:
        console.print(f"[red]Unexpected error: {e}[/red]")
        if verbose:
            console.print_exception()
        raise typer.Exit(code=1)


@app.command()
def info(
    contract: str = typer.Option(
        ..., 
        "--contract", "-c",
        help="Path to the data contract YAML file"
    )
):
    """Display information about a data contract."""
    
    try:
        contract_loader = ContractLoader()
        data_contract = contract_loader.load_contract(contract)
        
        console.print(f"\n[cyan]Contract:[/cyan] {data_contract.name}")
        console.print(f"[cyan]Version:[/cyan] {data_contract.version}")
        console.print(f"[cyan]Description:[/cyan] {data_contract.description or 'N/A'}")
        console.print(f"[cyan]Owner:[/cyan] {data_contract.owner or 'N/A'}")
        console.print(f"[cyan]Columns:[/cyan] {len(data_contract.columns)}")
        
        console.print(f"\n[yellow]Column Details:[/yellow]")
        for col in data_contract.columns:
            required = "✓" if col.required else "✗"
            console.print(f"  • {col.name} ({col.type}) - Required: {required}")
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
