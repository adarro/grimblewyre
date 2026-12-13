from setuptools import find_packages, setup

setup(
    name="grimblewyre-firetv",
    version="0.1.0.dev1",
    packages=find_packages(),
    install_requires=["aiohttp>=3.0"],
    python_requires=">=3.8",
)
