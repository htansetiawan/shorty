#!/usr/bin/env python3
import click
from database import get_db_connection
from tabulate import tabulate

@click.group()
def cli():
    """Database utility commands for Shorty"""
    pass

@cli.command()
@click.option('--limit', default=10, help='Number of records to show')
def list_urls(limit):
    """List all URLs in the database"""
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT short_code, original_url, clicks, created_at FROM urls ORDER BY created_at DESC LIMIT %s",
                (limit,)
            )
            results = cursor.fetchall()
            
            if results:
                headers = ["Short Code", "Original URL", "Clicks", "Created"]
                rows = [(r['short_code'], r['original_url'][:50] + '...' if len(r['original_url']) > 50 else r['original_url'], 
                        r['clicks'], r['created_at']) for r in results]
                click.echo(tabulate(rows, headers=headers, tablefmt="grid"))
            else:
                click.echo("No URLs found in database")

@cli.command()
def stats():
    """Show database statistics"""
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            # Total URLs
            cursor.execute("SELECT COUNT(*) as count FROM urls")
            total = cursor.fetchone()['count']
            
            # Total clicks
            cursor.execute("SELECT SUM(clicks) as total_clicks FROM urls")
            total_clicks = cursor.fetchone()['total_clicks'] or 0
            
            # Most clicked
            cursor.execute(
                "SELECT short_code, original_url, clicks FROM urls ORDER BY clicks DESC LIMIT 5"
            )
            top_urls = cursor.fetchall()
            
            click.echo(f"\n=== Database Statistics ===")
            click.echo(f"Total URLs: {total}")
            click.echo(f"Total Clicks: {total_clicks}")
            
            if top_urls:
                click.echo(f"\nTop 5 Most Clicked URLs:")
                for url in top_urls:
                    click.echo(f"  {url['short_code']} ({url['clicks']} clicks): {url['original_url'][:50]}...")

@cli.command()
@click.argument('search_term')
def search(search_term):
    """Search for URLs containing the search term"""
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM urls WHERE original_url LIKE %s OR short_code LIKE %s",
                (f"%{search_term}%", f"%{search_term}%")
            )
            results = cursor.fetchall()
            
            if results:
                headers = ["Short Code", "Original URL", "Clicks"]
                rows = [(r['short_code'], r['original_url'][:50] + '...', r['clicks']) for r in results]
                click.echo(tabulate(rows, headers=headers, tablefmt="grid"))
            else:
                click.echo(f"No URLs found matching '{search_term}'")

@cli.command()
@click.argument('short_code')
def details(short_code):
    """Show details for a specific short code"""
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM urls WHERE short_code = %s", (short_code,))
            result = cursor.fetchone()
            
            if result:
                click.echo(f"\n=== URL Details ===")
                click.echo(f"Short Code: {result['short_code']}")
                click.echo(f"Original URL: {result['original_url']}")
                click.echo(f"Clicks: {result['clicks']}")
                click.echo(f"Created: {result['created_at']}")
                click.echo(f"ID: {result['id']}")
            else:
                click.echo(f"Short code '{short_code}' not found")

@cli.command()
@click.confirmation_option(prompt='Are you sure you want to clear all URLs?')
def clear():
    """Clear all URLs from the database"""
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM urls")
            conn.commit()
            click.echo("All URLs have been cleared from the database")

if __name__ == '__main__':
    cli()