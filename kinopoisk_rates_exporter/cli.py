import click
import json
import requests
from .scraper import scrape_user_votes, save_votes_to_csv, CaptchaError
from .logger import logger
from .utils import parse_cookie_string

@click.group()
def cli():
    """Kinopoisk Rates Exporter CLI."""
    pass

@cli.command()
@click.argument("user_id")
@click.option("--output", "-o", default="kinopoisk_votes.csv", help="Output CSV filename.")
@click.option("--cookies", "-c", help="Cookies as a string (e.g. 'key1=value1; key2=value2').")
@click.option("--cookies-file", "-f", type=click.Path(exists=True), help="Path to a JSON file containing cookies.")
def export(user_id, output, cookies, cookies_file):
    """Export user votes to a CSV file."""
    cookie_dict = None
    if cookies:
        cookie_dict = parse_cookie_string(cookies)
        click.secho("✓ Cookies loaded from string", fg="green", dim=True)
    elif cookies_file:
        with open(cookies_file, "r") as f:
            cookie_dict = json.load(f)
        click.secho(f"✓ Cookies loaded from {cookies_file}", fg="green", dim=True)

    logger.info(f"CLI: Starting export for user {user_id} to {output}")
    click.echo(f"\n🎬 Starting export for user ID: {click.style(user_id, fg='cyan', bold=True)}")
    votes = []
    total_expected = None
    current_page = 1

    def set_total(total):
        nonlocal total_expected
        total_expected = total

    try:
        # Use a dummy iterable and manually update the bar to have more control
        # OR just use the generator and update length when found.
        # click.progressbar length can be updated.
        
        with click.progressbar(
            length=1000, # Initial guess, will be updated
            label="📥 Scraping",
            show_pos=True,
            show_percent=True,
        ) as bar:
            # We'll update the bar manually since we are yielding items
            # But click.progressbar also works with iterables.
            
            # Helper to update bar label with more info
            def update_label():
                info = f"Scraping | Page {current_page} | Votes: {len(votes)}"
                if total_expected:
                    info += f" / {total_expected}"
                bar.label = info

            gen = scrape_user_votes(user_id, cookies=cookie_dict, on_total_votes=set_total)
            
            last_votes_count = 0
            for vote in gen:
                votes.append(vote)
                if total_expected:
                    bar.length = total_expected
                
                # Check if we moved to a new page (by checking if more than 50 items)
                # This is a bit hacky since we yield one by one.
                # A better way is to track page in scraper and yield that too.
                # But for now, let's just update the bar for each vote.
                bar.update(1)
                
                if len(votes) // 50 > (len(votes) - 1) // 50:
                    current_page += 1
                
                update_label()

        if not votes:
            click.secho("\n⚠️  No votes found!", fg="yellow", bold=True)
            click.echo("This could mean:")
            click.echo("  • The user has no rated movies")
            click.echo("  • The page layout has changed")
            click.echo("  • You need to provide session cookies")
            logger.warning(f"CLI: No votes found for user {user_id}")
            return
        
        save_votes_to_csv(votes, output)
        logger.info(f"CLI: Successfully exported {len(votes)} votes")
        click.echo()
        click.secho(f"✅ Success! Saved {len(votes)} votes to {output}", fg="green", bold=True)
        
    except CaptchaError as e:
        logger.error(f"CLI: Captcha error: {e}")
        click.echo()
        click.secho("🤖 Captcha Detected!", fg="yellow", bold=True)
        click.echo()
        click.echo("Kinopoisk is asking to verify you're not a robot.")
        click.echo()
        click.secho("How to fix this:", fg="cyan", bold=True)
        click.echo("  1. Open Kinopoisk in your browser and log in")
        click.echo("  2. Copy your session cookies")
        click.echo("  3. Run the command again with:")
        click.echo()
        click.secho('     kp-export export <USER_ID> --cookies "your_cookies_here"', fg="white", dim=True)
        click.echo()
        
    except requests.RequestException as e:
        logger.exception(f"CLI: Network error for user {user_id}")
        click.echo()
        click.secho("🌐 Network Error!", fg="red", bold=True)
        click.echo(f"Failed to connect to Kinopoisk: {str(e)}")
        click.echo()
        click.echo("Please check your internet connection and try again.")
        
    except Exception as e:
        logger.exception(f"CLI: Export failed for user {user_id}")
        click.echo()
        click.secho("❌ Error!", fg="red", bold=True)
        click.echo(f"An unexpected error occurred: {str(e)}")
        click.echo()
        click.echo("Check the log file for more details:")
        click.secho("  kinopoisk_exporter.log", fg="white", dim=True)


if __name__ == "__main__":
    cli()
