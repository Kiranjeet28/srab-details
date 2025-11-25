from setuptools import setup, find_packages

setup(
    name="tpo_scraper",
    version="1.0.0",
    description="Automated HR contact scraper for Training & Placement Cell",
    author="Kiranjeet Kour",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        "requests",
        "beautifulsoup4",
        "lxml",
        "validators",
        "tqdm",
        "python-dotenv",
        "pandas",
        "selenium",
        "webdriver-manager",
        "regex"
    ],
    entry_points={
        "console_scripts": [
            "tpo-run = scripts.run_all:main",
        ]
    },
)
