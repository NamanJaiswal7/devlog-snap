"""CLI interface for DevLog."""

import click
from datetime import datetime

from devlog import __version__
from devlog import db


@click.group()
@click.version_option(version=__version__, prog_name="devlog")
def main():
    """DevLog - Track your daily coding progress.
    
    A simple CLI tool to log what you worked on today.
    """
    db.init_db()


@main.command()
@click.argument("message", nargs=-1, required=True)
@click.option("-p", "--project", help="Project name")
@click.option("-t", "--tags", help="Comma-separated tags")
def add(message, project, tags):
    """Add a new log entry.
    
    Example: devlog add Fixed the login bug
    """
    content = " ".join(message)
    tag_list = [t.strip() for t in tags.split(",")] if tags else None
    
    entry_id = db.add_entry(content, project=project, tags=tag_list)
    
    click.echo(click.style("✓ ", fg="green") + f"Entry #{entry_id} added!")
    
    if project:
        click.echo(f"  Project: {project}")


@main.command()
@click.option("-n", "--limit", default=10, help="Number of entries to show")
@click.option("-p", "--project", help="Filter by project")
@click.option("--today", is_flag=True, help="Show only today's entries")
def log(limit, project, today):
    """Show recent log entries."""
    date_filter = datetime.now().strftime("%Y-%m-%d") if today else None
    entries = db.get_entries(limit=limit, project=project, date=date_filter)
    
    if not entries:
        click.echo("No entries found.")
        return
    
    for entry in entries:
        timestamp = entry["created_at"]
        # parse and format nicely
        try:
            dt = datetime.fromisoformat(timestamp)
            time_str = dt.strftime("%b %d, %H:%M")
        except:
            time_str = timestamp[:16] if timestamp else "?"
        
        # entry header
        header = click.style(f"#{entry['id']}", fg="cyan") + f" [{time_str}]"
        if entry["project"]:
            header += click.style(f" ({entry['project']})", fg="yellow")
        
        click.echo(header)
        click.echo(f"  {entry['content']}")
        
        if entry["tags"]:
            tags = entry["tags"].split(",")
            tag_str = " ".join([click.style(f"#{t}", fg="blue") for t in tags])
            click.echo(f"  {tag_str}")
        
        click.echo()


@main.command()
@click.argument("entry_id", type=int)
def show(entry_id):
    """Show a specific entry by ID."""
    entry = db.get_entry_by_id(entry_id)
    
    if not entry:
        click.echo(f"Entry #{entry_id} not found.", err=True)
        return
    
    click.echo(click.style(f"Entry #{entry['id']}", fg="cyan", bold=True))
    click.echo(f"Created: {entry['created_at']}")
    
    if entry["project"]:
        click.echo(f"Project: {entry['project']}")
    
    click.echo()
    click.echo(entry["content"])
    
    if entry["tags"]:
        click.echo()
        click.echo(f"Tags: {entry['tags']}")


@main.command()
@click.argument("entry_id", type=int)
@click.confirmation_option(prompt="Are you sure you want to delete this entry?")
def delete(entry_id):
    """Delete a log entry."""
    if db.delete_entry(entry_id):
        click.echo(f"Entry #{entry_id} deleted.")
    else:
        click.echo(f"Entry #{entry_id} not found.", err=True)


@main.command()
def projects():
    """List all projects."""
    project_list = db.get_projects()
    
    if not project_list:
        click.echo("No projects yet. Add entries with -p/--project to create one.")
        return
    
    click.echo("Projects:")
    for p in project_list:
        click.echo(f"  • {p}")


@main.command()
def stats():
    """Show your logging stats."""
    s = db.get_stats()
    
    click.echo(click.style("📊 Your DevLog Stats", bold=True))
    click.echo()
    click.echo(f"  Total entries:     {s['total_entries']}")
    click.echo(f"  Logged today:      {s['entries_today']}")
    click.echo(f"  This week:         {s['entries_this_week']}")
    click.echo(f"  Active projects:   {s['unique_projects']}")


if __name__ == "__main__":
    main()
