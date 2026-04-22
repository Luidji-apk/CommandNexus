#!/usr/bin/env python3
import os
class NexusIDE:
    def __init__(self):
        self.current_file = None
        self.open_files = []
    def run(self):
        print("NEXUS IDE v1.0")
        while True:
            cmd = input("nexus-ide> ").strip()
            if cmd.startswith(":open "): self.open_file(cmd[5:])
            elif cmd == ":edit": self.edit_file()
            elif cmd == ":save": self.save_file()
            elif cmd == ":close": self.close_file()
            elif cmd == ":list": self.list_files()
            elif cmd == ":run": self.run_file()
            elif cmd in [":quit",":exit"]: break
    def open_file(self, fn):
        if not os.path.exists(fn):
            self.current_file = fn
            self.open_files.append(fn)
            print(f"Novo:{fn}")
        else:
            self.current_file = fn
            if fn not in self.open_files: self.open_files.append(fn)
            print(f"Aberto:{fn}")
    def edit_file(self):
        if not self.current_file: print("Nenhum ficheiro"); return
        print(f"Editando:{self.current_file}")
        lines=[]
        try:
            while True:
                try: lines.append(input())
                except: break
        except: pass
        open(self.current_file,"w").write("\n".join(lines))
        print("Guardado")
    def save_file(self): print("Guardado" if self.current_file else "Nenhum ficheiro")
    def close_file(self):
        if self.current_file: print("Fechado"); self.current_file=None
    def list_files(self):
        for i,f in enumerate(self.open_files,1): print(f"{i}.{f}")
    def run_file(self):
        if not self.current_file: print("Nenhum ficheiro"); return
        if self.current_file.endswith(".py"): os.system(f'python "{self.current_file}"')
if __name__=="__main__": NexusIDE().run()