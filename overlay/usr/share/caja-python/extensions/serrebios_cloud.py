"""Open cloud folders or launch setup from the Caja context menu."""
import subprocess
from gi.repository import Caja, GObject


class CloudStorage(GObject.GObject, Caja.MenuProvider):
    def get_background_items(self, *args):
        item = Caja.MenuItem(name="SerrebiOS::Cloud", label="Cloud storage",
                             tip="Open a cloud folder or set up an account", icon="folder-remote")
        menu = Caja.Menu()
        item.set_submenu(menu)
        for service in ("SeaDrive", "Dropbox", "OneDrive"):
            action = Caja.MenuItem(name="SerrebiOS::" + service, label=service,
                                   tip="Open or set up " + service, icon="folder-remote")
            action.connect("activate", self.open_folder, service)
            menu.append_item(action)
        return [item]

    def get_file_items(self, *args):
        return self.get_background_items()

    def open_folder(self, item, service):
        subprocess.Popen(["/usr/local/bin/serrebios-cloud", service, "open"])
