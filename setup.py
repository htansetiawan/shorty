from setuptools import setup, find_packages

with open("requirements.txt") as f:
    requirements = f.read().splitlines()

setup(
    name="shorty",
    version="1.0.0",
    description="A simple URL shortener CLI with caching",
    py_modules=["shorty", "url_service", "database", "cache"],
    install_requires=requirements,
    entry_points={
        'console_scripts': [
            'shorty=shorty:cli',
        ],
    },
    python_requires=">=3.7",
)