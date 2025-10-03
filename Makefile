.PHONY: install reinstall uninstall db-init db-upgrade db-downgrade setup clean

install:
	pipx install --editable .

reinstall:
	pipx reinstall finance

uninstall:
	pipx uninstall finance

db-init:
	alembic upgrade head

db-upgrade:
	alembic upgrade head

db-downgrade:
	alembic downgrade -1

setup: install db-init
	@echo "Setup complete! Run 'finance' to start."

clean:
	rm -rf dist/ build/ *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} +
