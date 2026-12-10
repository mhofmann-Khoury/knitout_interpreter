Dependencies
============

Python Versions
---------------

.. list-table::
   :header-rows: 1

   * - Python
     - Supported
   * - 3.12
     - Yes
   * - 3.13
     - Yes
   * - 3.14
     - Yes (3.14.2 or later; 3.14.1 is excluded)
   * - 3.15
     - No (``parglare`` declares ``<3.15``)

Runtime Dependencies
--------------------

- `parglare <https://github.com/igordejanovic/parglare>`_ (>= 0.21.1): parses knitout files.
- `virtual-knitting-machine <https://pypi.org/project/virtual-knitting-machine/>`_ (>= 0.1.0): simulates the knitting machine.
- `knit-graphs <https://pypi.org/project/knit-graphs/>`_ (>= 0.2.0): knit graph data structures.

Development Groups
------------------

- ``dev``: black, ruff, isort, mypy, pre-commit, pytest
- ``docs``: sphinx (>= 8.2), sphinx-rtd-theme, sphinx-autoapi, myst-parser
