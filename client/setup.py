from setuptools import setup, find_packages
import os

# Read README from current directory
here = os.path.abspath(os.path.dirname(__file__))
readme_path = os.path.join(here, "README.md")
long_description = ""
if os.path.exists(readme_path):
    with open(readme_path, encoding="utf-8") as f:
        long_description = f.read()

setup(
    name="vdatalink",
    version="1.0.0",
    description="Python client library for VN Financial Data Exchange - A Nasdaq Data Link alternative",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="VN Financial Data Exchange",
    author_email="admin@exchange.vn",
    url="https://github.com/vn-data-exchange/Data_API_2",
    packages=find_packages(),
    install_requires=[
        "requests>=2.28.0",
        "pandas>=1.5.0",
    ],
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Financial and Insurance Industry",
        "Intended Audience :: Science/Research",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Office/Business :: Financial :: Investment",
        "License :: OSI Approved :: MIT License",
    ],
    keywords="finance data exchange nasdaq quandl vdatalink",
)
