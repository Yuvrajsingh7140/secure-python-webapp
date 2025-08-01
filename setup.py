#!/usr/bin/env python3
"""
Setup script for Secure Python Web Application.
Allows installation as a Python package.
"""

from setuptools import setup, find_packages
import os

# Read the version from VERSION file
def read_version():
    version_file = os.path.join(os.path.dirname(__file__), 'app', 'VERSION')
    if os.path.exists(version_file):
        with open(version_file, 'r') as f:
            return f.read().strip()
    return '1.0.0'

# Read the README file
def read_readme():
    readme_file = os.path.join(os.path.dirname(__file__), 'README.md')
    if os.path.exists(readme_file):
        with open(readme_file, 'r', encoding='utf-8') as f:
            return f.read()
    return ''

# Read requirements
def read_requirements(filename):
    req_file = os.path.join(os.path.dirname(__file__), filename)
    if os.path.exists(req_file):
        with open(req_file, 'r') as f:
            return [line.strip() for line in f if line.strip() and not line.startswith('#')]
    return []

setup(
    name='secure-python-webapp',
    version=read_version(),
    description='A production-ready Flask web application with comprehensive security features',
    long_description=read_readme(),
    long_description_content_type='text/markdown',
    author='DevOps Team',
    author_email='devops@example.com',
    url='https://github.com/yourorg/secure-python-webapp',
    license='MIT',

    packages=find_packages(),
    include_package_data=True,
    zip_safe=False,

    python_requires='>=3.9',
    install_requires=read_requirements('requirements.txt'),
    extras_require={
        'dev': read_requirements('requirements-dev.txt'),
        'test': [
            'pytest>=7.0.0',
            'pytest-flask>=1.2.0',
            'pytest-cov>=4.0.0',
            'pytest-mock>=3.10.0',
        ],
    },

    entry_points={
        'console_scripts': [
            'secure-webapp=app.main:cli',
        ],
    },

    classifiers=[
        'Development Status :: 5 - Production/Stable',
        'Environment :: Web Environment',
        'Framework :: Flask',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
        'Programming Language :: Python',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Topic :: Internet :: WWW/HTTP :: Dynamic Content',
        'Topic :: Internet :: WWW/HTTP :: WSGI :: Application',
        'Topic :: Security',
        'Topic :: Software Development :: Libraries :: Python Modules',
    ],

    keywords='flask web application security devops docker kubernetes',

    project_urls={
        'Bug Reports': 'https://github.com/yourorg/secure-python-webapp/issues',
        'Source': 'https://github.com/yourorg/secure-python-webapp',
        'Documentation': 'https://github.com/yourorg/secure-python-webapp/wiki',
    },
)
