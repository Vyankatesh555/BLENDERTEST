import bpy, subprocess, os
bl_info = {"name": "GitSave", "blender": (2, 80, 0), "category": "System"}

def git(d, *a):
    return subprocess.run(["git", *a], cwd=d, capture_output=True, text=True)

class WM_OT_save_sync(bpy.types.Operator):
    bl_idname = "wm.save_sync"; bl_label = "Save & Sync"
    title: bpy.props.StringProperty(name="Title")
    def invoke(self, c, e):
        if not bpy.data.filepath:
            return bpy.ops.wm.save_as_mainfile('INVOKE_DEFAULT')
        return c.window_manager.invoke_props_dialog(self)
    def execute(self, c):
        if not self.title.strip():
            self.report({'ERROR'}, "Title required"); return {'CANCELLED'}
        bpy.ops.wm.save_mainfile()
        d = os.path.dirname(bpy.data.filepath)
        git(d, "add", "-A"); git(d, "commit", "-m", self.title)
        r = git(d, "pull", "--rebase")
        if r.returncode:
            git(d, "rebase", "--abort")
            self.report({'ERROR'}, "Conflict: someone changed this file. Saved locally only."); return {'CANCELLED'}
        r = git(d, "push")
        self.report({'INFO' if not r.returncode else 'ERROR'}, "Synced" if not r.returncode else r.stderr[:100])
        return {'FINISHED'}

keys = []
def register():
    bpy.utils.register_class(WM_OT_save_sync)
    km = bpy.context.window_manager.keyconfigs.addon.keymaps.new("Window", space_type='EMPTY')
    keys.append((km, km.keymap_items.new("wm.save_sync", 'S', 'PRESS', ctrl=True)))
def unregister():
    for km, k in keys: km.keymap_items.remove(k)
    keys.clear(); bpy.utils.unregister_class(WM_OT_save_sync)