from setuptools import setup, find_packages

setup(
    name="ai-humanizer",
    version="1.0.0",
    description="AI Text Humanizer - Transform AI-generated text to sound naturally human",
    author="soboh",
    packages=find_packages(),
    package_dir={"": "."},
    include_package_data=True,
    package_data={"": ["data/*.json", "config.yaml"]},
    install_requires=[
        "anthropic>=0.39.0",
        "ollama>=0.4.0",
        "click>=8.1.0",
        "fastapi>=0.115.0",
        "uvicorn[standard]>=0.32.0",
        "jinja2>=3.1.0",
        "pyyaml>=6.0",
        "python-dotenv>=1.0.0",
        "nltk>=3.9.0",
        "textstat>=0.7.0",
        "rich>=13.0.0",
    ],
    entry_points={
        "console_scripts": [
            "humanize=src.cli:main",
            "humanize-web=src.web.app:run_server",
        ],
    },
    python_requires=">=3.10",
)
