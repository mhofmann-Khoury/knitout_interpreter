Installation
============

Requirements
------------

- **Python**: 3.12 through 3.14. Python 3.15 is not yet supported because the ``parglare`` parser dependency declares ``<3.15``. Python 3.14.1 is excluded; use 3.14.2 or later.
- **Operating System**: Windows, macOS, or Linux

The required dependencies (``parglare``, ``virtual-knitting-machine`` >= 0.1.0 and ``knit-graphs`` >= 0.2.0) are installed automatically.
See :doc:`dependencies` for details.

Install from PyPI
-----------------

Install the latest stable release with pip:

.. code-block:: bash

    pip install knitout-interpreter

or add it to a Poetry project:

.. code-block:: bash

    poetry add knitout-interpreter

To verify the installation:

.. code-block:: python

    from importlib.metadata import version
    print(version("knitout-interpreter"))

Install from Test-PyPI
----------------------

Pre-release versions are published to Test-PyPI:

.. code-block:: bash

    pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ knitout-interpreter

.. warning::
    Test-PyPI releases may be unstable and should only be used for testing purposes.

Development Installation
------------------------

The project uses `Poetry <https://python-poetry.org/>`_ to manage its environment:

.. code-block:: bash

    git clone https://github.com/mhofmann-Khoury/knitout_interpreter.git
    cd knitout_interpreter
    poetry install --with dev,docs
    poetry run pre-commit install
    poetry run pytest

The ``dev`` group provides black, ruff, isort, mypy, pre-commit and pytest. The ``docs`` group provides Sphinx and its extensions.

Building These Docs Locally
---------------------------

The API reference is generated from docstrings and is not stored in git:

.. code-block:: bash

    poetry run sphinx-apidoc -o docs/source/api src/knitout_interpreter/ --force --module-first --separate --no-toc
    poetry run sphinx-build -b html docs/source/ docs/build/html/ -W --keep-going

The generated site is written to ``docs/build/html/``.

Next Steps
----------

1. Read the :doc:`quickstart` guide
2. Try the :doc:`examples`
3. Explore the :doc:`core_components`
