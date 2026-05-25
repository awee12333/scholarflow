"""CLI interface for ScholarFlow."""
import asyncio
import json
import click
from backend.services.pipeline import run_pipeline, load_sample_data


@click.group()
def cli():
    """ScholarFlow — AI scholarship manager for GameFi ecosystems."""
    pass


@cli.command()
def evaluate():
    """Run the full evaluation pipeline and display performance scores."""
    click.echo("🎮 ScholarFlow — Running Performance Evaluation Pipeline...")
    click.echo("=" * 60)

    result = asyncio.run(run_pipeline())

    click.echo("\n📊 Performance Scores:")
    click.echo("-" * 60)
    for score in result.performance_scores:
        emoji = "🥇" if score.tier_recommendation == "gold" else "🥈" if score.tier_recommendation == "silver" else "🥉"
        click.echo(f"  {emoji} {score.scholar_name:<18} Score: {score.overall_score:>5.1f}/100  Tier: {score.tier_recommendation}")

    click.echo(f"\n✅ Evaluated {len(result.performance_scores)} scholars")
    click.echo(f"📈 Average Score: {result.ops_report.avg_performance_score:.1f}/100")
    click.echo(f"🏆 Top Performer: {result.ops_report.top_performer}")


@cli.command()
def report():
    """Generate the full ops report."""
    click.echo("🎮 ScholarFlow — Generating Ops Report...")
    click.echo("=" * 60)

    result = asyncio.run(run_pipeline())
    report = result.ops_report

    click.echo(f"\n📋 {report.summary}")
    click.echo(f"\n  Total Scholars:     {report.total_scholars}")
    click.echo(f"  Active:             {report.active_scholars}")
    click.echo(f"  Flagged/Probation:  {report.flagged_scholars}")
    click.echo(f"  Total Payouts:      ${report.total_payouts_usd:.2f}")
    click.echo(f"  Avg Performance:    {report.avg_performance_score:.1f}/100")
    click.echo(f"  Top Performer:      {report.top_performer}")

    click.echo("\n🚨 Fraud Alerts:")
    for alert in result.fraud_alerts:
        risk_bar = "🔴" if alert.risk_score >= 0.7 else "🟡" if alert.risk_score >= 0.4 else "🟢"
        click.echo(f"  {risk_bar} {alert.scholar_name}: risk={alert.risk_score:.2f} — {alert.recommendation}")
        for flag in alert.flags:
            click.echo(f"      ⚠️  {flag}")

    click.echo("\n💡 Recommendations:")
    for rec in report.recommendations:
        click.echo(f"  • {rec}")

    click.echo(f"\n🤖 Token Usage: {result.token_usage['total_tokens']} tokens across {len(result.token_usage['agents'])} agents")


@cli.command()
def demo():
    """Run a full demo showing all pipeline stages."""
    click.echo("🎮 ScholarFlow — Full Demo Pipeline")
    click.echo("=" * 60)
    click.echo("🏛️  Guild: Phantom Guild")
    click.echo("🤖 Agents: Scholar Tracker → Performance Scorer ∥ Payout Calculator → Fraud Detector → Ops Reporter")
    click.echo("")

    result = asyncio.run(run_pipeline())

    # Stage 1
    click.echo("━━━ Stage 1: Scholar Tracker (deterministic) ━━━")
    for s in result.scholars:
        status_emoji = "✅" if s.status == "active" else "⚠️" if s.status == "probation" else "🚩"
        click.echo(f"  {status_emoji} {s.name:<18} Tier: {s.tier:<8} Region: {s.region}")

    # Stage 2
    click.echo("\n━━━ Stage 2: Performance Scorer ∥ Payout Calculator (parallel) ━━━")
    click.echo("  [Performance Scores]")
    for score in result.performance_scores:
        click.echo(f"    {score.scholar_name:<18} {score.overall_score:>5.1f}/100 → {score.tier_recommendation}")
    click.echo("  [Payout Recommendations]")
    for payout in result.payout_recommendations:
        bonus = " +BONUS" if payout.bonus_applied else ""
        click.echo(f"    {payout.scholar_name:<18} ${payout.total_earned_usd:>7.2f} → Scholar: ${payout.scholar_payout:.2f}{bonus}")

    # Stage 3
    click.echo("\n━━━ Stage 3: Fraud Detector (mimo-v2.5pro) ━━━")
    if result.fraud_alerts:
        for alert in result.fraud_alerts:
            click.echo(f"  🚨 {alert.scholar_name}: risk={alert.risk_score:.2f}")
            for flag in alert.flags:
                click.echo(f"      → {flag}")
    else:
        click.echo("  ✅ No fraud alerts detected")

    # Stage 4
    click.echo("\n━━━ Stage 4: Ops Reporter (synthesis) ━━━")
    click.echo(f"  {result.ops_report.summary}")
    click.echo("\n  Recommendations:")
    for rec in result.ops_report.recommendations:
        click.echo(f"    • {rec}")

    # Token usage
    click.echo("\n━━━ Token Usage Summary ━━━")
    for agent in result.token_usage["agents"]:
        click.echo(f"  {agent['agent_name']:<22} {agent['model_used']:<14} {agent['tokens_used']:>5} tokens  {agent['duration_ms']:.1f}ms")
    click.echo(f"  {'TOTAL':<22} {'':14} {result.token_usage['total_tokens']:>5} tokens")
    click.echo("\n✅ Demo complete!")


if __name__ == "__main__":
    cli()
