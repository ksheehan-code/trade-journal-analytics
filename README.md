[build-system]
requires = ["setuptools>=61"]
build-backend = "setuptools.build_meta"

[project]
name = "trade-journal-analytics"
version = "0.1.0"
description = "Reproducible performance analytics for a documented trade log"
readme = "README.md"
requires-python = ">=3.10"
license = { text = "MIT" }
dependencies = ["pandas>=2.0", "matplotlib>=3.7"]

[project.optional-dependencies]
dev = ["pytest>=7"]

[project.scripts]
tradejournal = "tradejournal.cli:main"

[tool.setuptools]
packages = ["tradejournal"]
