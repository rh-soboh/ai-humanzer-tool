"""CLI interface for the AI humanizer tool."""

import sys

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from src.core.config import load_config
from src.core.orchestrator import Orchestrator

console = Console()


@click.command()
@click.argument("text", required=False)
@click.option("-f", "--file", "input_file", type=click.Path(exists=True), help="Input file to humanize")
@click.option("-o", "--output", "output_file", type=click.Path(), help="Output file (default: stdout)")
@click.option(
    "-t", "--tone",
    type=click.Choice(["academic", "casual", "professional", "student"]),
    default=None,
    help="Tone profile",
)
@click.option("-s", "--strength", type=click.IntRange(1, 5), default=None, help="Humanization strength 1-5")
@click.option(
    "-e", "--engine",
    type=click.Choice(["claude", "ollama", "rules-only"]),
    default=None,
    help="Force specific engine",
)
@click.option("--compare", is_flag=True, help="Show before/after AI detection scores")
@click.option("--no-llm", is_flag=True, help="Skip LLM step, rules only")
@click.option("--verbose", is_flag=True, help="Show pipeline steps")
@click.option("--config", "config_path", type=click.Path(exists=True), help="Custom config file")
@click.option("--score-only", is_flag=True, help="Only score the text, don't humanize")
@click.option("--inplace", is_flag=True, help="Humanize file in place (requires --file)")
def main(
    text, input_file, output_file, tone, strength, engine,
    compare, no_llm, verbose, config_path, score_only, inplace,
):
    """AI Humanizer - Transform AI-generated text to sound naturally human.

    Provide TEXT as an argument, pipe it via stdin, or use --file.
    """
    # Validate --inplace usage
    if inplace and not input_file:
        console.print("[red]Error:[/red] --inplace requires --file/-f to specify which file to modify.")
        sys.exit(1)

    # Get input text
    input_text = _get_input_text(text, input_file)
    if not input_text:
        console.print("[red]Error:[/red] No input text provided. Use argument, --file, or pipe via stdin.")
        sys.exit(1)

    config = load_config(config_path)

    # Score-only mode
    if score_only:
        from src.core.scorer import score_text
        result = score_text(input_text)
        _display_score(result, "Input Text Score")
        return

    # Run humanization
    orchestrator = Orchestrator(config)

    if verbose:
        console.print(Panel("Starting humanization pipeline...", title="AI Humanizer", border_style="blue"))

    result = orchestrator.humanize(
        text=input_text,
        tone=tone,
        strength=strength,
        engine=engine,
        no_llm=no_llm,
    )

    if verbose:
        _display_verbose(result)

    # Write in-place if requested
    if inplace:
        with open(input_file, "w") as f:
            f.write(result.humanized_text)
        console.print(f"[green]File humanized in place:[/green] {input_file}")
        console.print(
            f"[dim]Score: {result.pre_score.overall_score} -> "
            f"{result.post_score.overall_score} | "
            f"Engine: {result.engine_used}[/dim]"
        )
        if compare:
            _display_comparison(result)
        return

    if compare:
        _display_comparison(result)
    elif output_file:
        with open(output_file, "w") as f:
            f.write(result.humanized_text)
        console.print(f"[green]Output written to:[/green] {output_file}")
        if verbose:
            console.print(f"Score: {result.pre_score.overall_score} -> {result.post_score.overall_score}")
    else:
        # Just output the humanized text
        if sys.stdout.isatty():
            console.print()
            console.print(Panel(result.humanized_text, title="Humanized Output", border_style="green"))
            console.print(
                f"\n[dim]Score: {result.pre_score.overall_score} -> "
                f"{result.post_score.overall_score} | "
                f"Engine: {result.engine_used} | "
                f"Iterations: {result.iterations}[/dim]"
            )
        else:
            # Piped output - just the raw text
            print(result.humanized_text)


def _get_input_text(text_arg: str | None, file_path: str | None) -> str:
    """Get input text from argument, file, or stdin."""
    if text_arg:
        return text_arg
    if file_path:
        with open(file_path) as f:
            return f.read()
    if not sys.stdin.isatty():
        return sys.stdin.read()
    return ""


def _display_score(score, title: str = "Score"):
    """Display a score result as a rich table."""
    from src.core.scorer import ScoreResult

    table = Table(title=title, border_style="blue")
    table.add_column("Metric", style="cyan")
    table.add_column("Score", style="yellow", justify="right")

    table.add_row("Overall AI Score", f"{score.overall_score}/100")
    table.add_row("Verdict", score.label)
    table.add_row("---", "---")
    table.add_row("Vocabulary Diversity", f"{score.vocabulary_diversity_score}")
    table.add_row("Sentence Variance", f"{score.sentence_variance_score}")
    table.add_row("Transition Density", f"{score.transition_density_score}")
    table.add_row("Perplexity", f"{score.perplexity_score}")
    table.add_row("Structure Uniformity", f"{score.structure_uniformity_score}")
    table.add_row("Contraction Usage", f"{score.contraction_score}")
    table.add_row("First Person Usage", f"{score.first_person_score}")
    table.add_row("Pattern Penalty", f"+{score.pattern_penalty}")

    console.print(table)


def _display_comparison(result):
    """Display before/after comparison."""
    console.print()

    # Score comparison table
    table = Table(title="AI Detection Score Comparison", border_style="blue")
    table.add_column("Metric", style="cyan")
    table.add_column("Before", style="red", justify="right")
    table.add_column("After", style="green", justify="right")
    table.add_column("Change", justify="right")

    pre = result.pre_score
    post = result.post_score

    def _change_str(before: float, after: float) -> str:
        diff = after - before
        if diff < 0:
            return f"[green]{diff:.1f}[/green]"
        elif diff > 0:
            return f"[red]+{diff:.1f}[/red]"
        return "0"

    table.add_row("Overall", f"{pre.overall_score}", f"{post.overall_score}", _change_str(pre.overall_score, post.overall_score))
    table.add_row("Vocabulary", f"{pre.vocabulary_diversity_score}", f"{post.vocabulary_diversity_score}", _change_str(pre.vocabulary_diversity_score, post.vocabulary_diversity_score))
    table.add_row("Sentence Var.", f"{pre.sentence_variance_score}", f"{post.sentence_variance_score}", _change_str(pre.sentence_variance_score, post.sentence_variance_score))
    table.add_row("Transitions", f"{pre.transition_density_score}", f"{post.transition_density_score}", _change_str(pre.transition_density_score, post.transition_density_score))
    table.add_row("Perplexity", f"{pre.perplexity_score}", f"{post.perplexity_score}", _change_str(pre.perplexity_score, post.perplexity_score))
    table.add_row("Structure", f"{pre.structure_uniformity_score}", f"{post.structure_uniformity_score}", _change_str(pre.structure_uniformity_score, post.structure_uniformity_score))
    table.add_row("Contractions", f"{pre.contraction_score}", f"{post.contraction_score}", _change_str(pre.contraction_score, post.contraction_score))
    table.add_row("First Person", f"{pre.first_person_score}", f"{post.first_person_score}", _change_str(pre.first_person_score, post.first_person_score))

    console.print(table)
    console.print()

    # Humanized output
    console.print(Panel(result.humanized_text, title="Humanized Output", border_style="green"))
    console.print(
        f"\n[dim]Engine: {result.engine_used} | "
        f"Iterations: {result.iterations} | "
        f"Stages: {' -> '.join(result.stages_applied)}[/dim]"
    )


def _display_verbose(result):
    """Display verbose pipeline information."""
    console.print(f"[dim]Stages applied: {' -> '.join(result.stages_applied)}[/dim]")
    console.print(f"[dim]Engine: {result.engine_used}[/dim]")
    console.print(f"[dim]Iterations: {result.iterations}[/dim]")
    console.print(f"[dim]Pre-score: {result.pre_score.overall_score} ({result.pre_score.label})[/dim]")
    console.print(f"[dim]Post-score: {result.post_score.overall_score} ({result.post_score.label})[/dim]")
    console.print()


if __name__ == "__main__":
    main()
