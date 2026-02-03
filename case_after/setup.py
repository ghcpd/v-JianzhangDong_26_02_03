from setuptools import setup, find_packages

setup(
    name="prettytable",
    version="1.0.1",
    description="A simple Python library for displaying tabular data in ASCII table format",
    author="Test",
    license="BSD",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.6",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: BSD License",
    ],
)
