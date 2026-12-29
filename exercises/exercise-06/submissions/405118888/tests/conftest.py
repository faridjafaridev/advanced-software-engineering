import os
import tempfile

# services open their database on import
os.environ["DATA_DIR"] = tempfile.mkdtemp()
