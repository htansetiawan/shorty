#!/usr/bin/env python3
import sys
import click
from url_service import URLService
from database import init_database

url_service = URLService()

@click.group(invoke_without_command=True)
@click.pass_context
def cli(ctx):
    """Shorty URL Shortener CLI"""
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())

@cli.command()
@click.argument('url')
@click.option('--stats', is_flag=True, help='Show statistics for the shortened URL')
def shorten(url, stats):
    """
    Shorten a URL.
    
    Usage: shorty shorten <url>
    """
    try:
        init_database()
        
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        short_code, source = url_service.shorten_url(url)
        
        if stats:
            url_stats = url_service.get_stats(short_code)
            if url_stats:
                click.echo(f"Short Code: {short_code}")
                click.echo(f"Original URL: {url_stats['original_url']}")
                click.echo(f"Clicks: {url_stats['clicks']}")
                click.echo(f"Created: {url_stats['created_at']}")
                click.echo(f"Source: {source}")
        else:
            source_indicator = {'cache': '[CACHE]', 'database': '[DB]', 'new': '[NEW]'}
            click.echo(f"{short_code} {source_indicator[source]}")
            
    except Exception as e:
        click.echo(f"Error: {str(e)}", err=True)
        sys.exit(1)

@cli.command()
@click.argument('short_code')
def expand(short_code):
    """
    Expand a short URL and increment click count.
    
    Usage: shorty expand <short_code>
    """
    try:
        init_database()
        
        original_url = url_service.get_original_url(short_code)
        
        if original_url:
            click.echo(original_url)
        else:
            click.echo(f"Error: Short code '{short_code}' not found", err=True)
            sys.exit(1)
            
    except Exception as e:
        click.echo(f"Error: {str(e)}", err=True)
        sys.exit(1)

@cli.command()
@click.argument('short_code')
def stats(short_code):
    """
    Show statistics for a short URL.
    
    Usage: shorty stats <short_code>
    """
    try:
        init_database()
        
        url_stats = url_service.get_stats(short_code)
        
        if url_stats:
            click.echo(f"Short Code: {short_code}")
            click.echo(f"Original URL: {url_stats['original_url']}")
            click.echo(f"Clicks: {url_stats['clicks']}")
            click.echo(f"Created: {url_stats['created_at']}")
        else:
            click.echo(f"Error: Short code '{short_code}' not found", err=True)
            sys.exit(1)
            
    except Exception as e:
        click.echo(f"Error: {str(e)}", err=True)
        sys.exit(1)

if __name__ == '__main__':
    cli()