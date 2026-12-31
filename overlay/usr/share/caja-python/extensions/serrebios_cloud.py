"""Open cloud folders, launch setup or copy share links from the Caja context menu."""
import pathlib
import shutil
import subprocess
from gi.repository import Caja, GObject


class CloudStorage(GObject.GObject, Caja.MenuProvider):
    def get_background_items(self, *args):
        item = Caja.MenuItem(name="SerrebiOS::Cloud", label="Cloud storage",
                             tip="Open a cloud folder or set up an account", icon="folder-remote")
        menu = Caja.Menu()
        item.set_submenu(menu)
        for service, label in (("SeaDrive", "SeaDrive"), ("Dropbox", "Dropbox"), ("OneDrive", "OneDrive"),
                               ("GoogleDrive", "Google Drive"),
                               ("pCloud", "pCloud"),
                               ("Rclone", "Rclone Manager"), ("iCloud", "iCloud in browser")):
            action = Caja.MenuItem(name="SerrebiOS::" + service, label=label,
                                   tip="Open or set up " + label, icon="folder-remote")
            action.connect("activate", self.open_folder, service)
            menu.append_item(action)
            if service == "GoogleDrive":
                action = Caja.MenuItem(name="SerrebiOS::GoogleDriveAdd", label="Add Google Drive account",
                                       tip="Connect one more Google account, with its own name and folder", icon="folder-remote")
                action.connect("activate", lambda item: subprocess.Popen(["/usr/local/bin/serrebios-cloud", "GoogleDrive", "add"]))
                menu.append_item(action)
        if shutil.which("gnome-online-accounts-gtk"):
            action = Caja.MenuItem(name="SerrebiOS::OnlineAccounts", label="Online Accounts",
                                   tip="Google, Microsoft 365, Nextcloud and WebDAV in the side pane", icon="folder-remote")
            action.connect("activate", lambda item: subprocess.Popen(["gnome-online-accounts-gtk"]))
            menu.append_item(action)
        return [item]

    def get_file_items(self, *args):
        return self.link_items(args[-1]) + self.get_background_items()

    def link_items(self, files):
        path = files[0].get_location().get_path() if len(files) == 1 else None
        home = pathlib.Path.home()
        if not path or not pathlib.Path(path).is_relative_to(home):
            return []
        # Two levels down in SeaDrive is a library: SeaDrive/My Libraries/Name.
        parts = pathlib.Path(path).relative_to(home).parts
        # A team's Dropbox folder has the team's name in it.
        service = "Dropbox" if parts and "Dropbox" in parts[0] else "".join(parts[:1])
        if len(parts) <= {"SeaDrive": 2, "OneDrive": 1, "Dropbox": 1}.get(service, len(parts)):
            return []
        items = []
        only_share = files[0].is_directory()
        for kind in ("share",) if only_share else ("share", "download"):
            item = Caja.MenuItem(name="SerrebiOS::Link" + kind, label=f"Copy {kind} link",
                                 tip="Anyone with the link can open this item", icon="edit-copy")
            item.connect("activate", self.copy_link, kind, path)
            items.append(item)
        return items

    def copy_link(self, item, kind, path):
        subprocess.Popen(["/usr/local/bin/serrebios-cloud-link", kind, path])

    def open_folder(self, item, service):
        subprocess.Popen(["/usr/local/bin/serrebios-cloud", service, "open"])
