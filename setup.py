from setuptools import setup, find_packages

setup(
    name='intelmarketer',
    version='0.0.1',
    description="This is an abstraction layer that allows to use advertising APIs of different platforms in one single use.",
    author="Hamza Alaoui",
    packages=find_packages(),
    include_dirs=[
        "tests"
    ]
    # install_requires=[
    # ],
)