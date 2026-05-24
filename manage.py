#!/usr/bin/env python
"""
CLI Management Script for IDS System
Provides useful commands for system administration
"""
import click
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from backend.app import create_app
from backend.database import create_user, reset_database
from backend.models import db, User, Alert, Prediction, EncryptedLog

app = create_app()

@click.group()
def cli():
    """IDS System Management CLI"""
    pass

@cli.command()
@click.option('--config', default='development', help='Configuration name')
def init_db(config):
    """Initialize the database"""
    with app.app_context():
        print("Initializing database...")
        db.create_all()
        print("✓ Database initialized successfully")

@cli.command()
@click.option('--yes', is_flag=True, help='Skip confirmation')
def reset_db(yes):
    """Reset database (DESTRUCTIVE - clears all data)"""
    if not yes:
        if not click.confirm('⚠ This will delete all data. Continue?'):
            click.echo("Cancelled")
            return
    
    with app.app_context():
        reset_database(app)
        click.echo("✓ Database reset complete")

@cli.command()
@click.option('--username', prompt='Username', help='Username')
@click.option('--email', prompt='Email', help='Email address')
@click.option('--password', prompt=True, hide_input=True, confirmation_prompt=True, help='Password')
@click.option('--role', default='user', help='Role (user, analyst, admin)')
def create_user_cmd(username, email, password, role):
    """Create new user"""
    try:
        with app.app_context():
            user = create_user(username, email, password, role)
            click.echo(f"✓ User created: {username} ({role})")
    except Exception as e:
        click.echo(f"✗ Error: {str(e)}", err=True)
        sys.exit(1)

@cli.command()
def list_users():
    """List all users"""
    with app.app_context():
        users = User.query.all()
        if not users:
            click.echo("No users found")
            return
        
        click.echo("Users:")
        for user in users:
            status = "✓" if user.is_active else "✗"
            click.echo(f"  {status} {user.username} ({user.role}) - {user.email}")

@cli.command()
def stats():
    """Show system statistics"""
    with app.app_context():
        total_users = User.query.count()
        total_predictions = Prediction.query.count()
        total_alerts = Alert.query.count()
        malicious = Prediction.query.filter_by(prediction='MALICIOUS').count()
        benign = Prediction.query.filter_by(prediction='BENIGN').count()
        open_alerts = Alert.query.filter_by(status='open').count()
        
        click.echo("System Statistics:")
        click.echo(f"  Users:           {total_users}")
        click.echo(f"  Total Predictions: {total_predictions}")
        click.echo(f"    - Benign:      {benign}")
        click.echo(f"    - Malicious:   {malicious}")
        click.echo(f"  Total Alerts:    {total_alerts}")
        click.echo(f"    - Open:        {open_alerts}")

@cli.command()
@click.option('--days', default=90, help='Retention days')
def cleanup_logs(days):
    """Clean up old logs"""
    from backend.services import get_log_service
    
    with app.app_context():
        service = get_log_service()
        deleted = service.cleanup_old_logs(retention_days=days)
        click.echo(f"✓ Deleted {deleted} old logs (retention: {days} days)")

@cli.command()
@click.option('--limit', default=10, help='Number of alerts')
def recent_alerts(limit):
    """Show recent alerts"""
    with app.app_context():
        alerts = Alert.query.order_by(Alert.created_at.desc()).limit(limit).all()
        if not alerts:
            click.echo("No alerts found")
            return
        
        click.echo(f"Recent Alerts (last {limit}):")
        for alert in alerts:
            icon = "⚠" if alert.status == 'open' else "✓"
            click.echo(f"  {icon} [{alert.severity.upper()}] {alert.alert_type} - {alert.description[:50]}")

@cli.command()
def check_health():
    """Check system health"""
    click.echo("Checking system health...")
    
    with app.app_context():
        try:
            # Check database
            db.session.execute(db.text('SELECT 1'))
            click.echo("  ✓ Database: OK")
        except Exception as e:
            click.echo(f"  ✗ Database: {str(e)}", err=True)
        
        try:
            # Check models
            User.query.first()
            click.echo("  ✓ Models: OK")
        except Exception as e:
            click.echo(f"  ✗ Models: {str(e)}", err=True)
        
        try:
            # Check ML model
            from backend.ml import get_ml_model
            model = get_ml_model()
            click.echo(f"  ✓ ML Model: {'Loaded' if model.is_loaded else 'Not found'}")
        except Exception as e:
            click.echo(f"  ✗ ML Model: {str(e)}", err=True)
        
        click.echo("✓ Health check complete")

if __name__ == '__main__':
    cli()
