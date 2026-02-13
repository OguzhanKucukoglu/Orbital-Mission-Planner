"""Orbital Mission Planner - Entry Point

Initialise logging and launch the Tkinter application.
"""

from tkinter import Tk
from logging_config import setup_logging
from gui import HohmannTransferGUI


def main() -> None:
    """Configure logging and start the GUI event loop."""
    setup_logging()

    root = Tk()
    app = HohmannTransferGUI(root)  # noqa: F841
    root.mainloop()


if __name__ == "__main__":
    main()
