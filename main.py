import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from file_types import FILE_TYPES

# Lista para armazenar as ações feitas (para desfazer depois)
log_actions = []

# Função para registrar mensagens no log
def log_message(message):
    log_box.configure(state='normal')
    log_box.insert(tk.END, message + "\n")
    log_box.configure(state='disabled')
    log_box.see(tk.END)

# Função para escolher a pasta
def select_folder():
    folder_selected = filedialog.askdirectory()
    if folder_selected:
        folder_path.set(folder_selected)
        log_message(f"Pasta selecionada: {folder_selected}")

# Função principal: organiza os arquivos
def organize_files():
    base_path = folder_path.get()
    if not base_path:
        messagebox.showwarning("Aviso", "Selecione uma pasta primeiro.")
        return

    log_message("Iniciando organização...")

    try:
        for file in os.listdir(base_path):
            file_path = os.path.join(base_path, file)

            if os.path.isfile(file_path):
                file_ext = os.path.splitext(file)[1].lower()

                for folder, extensions in FILE_TYPES.items():
                    if file_ext in extensions:
                        dest_folder = os.path.join(base_path, folder)

                        # Cria a pasta se não existir
                        if not os.path.exists(dest_folder):
                            os.makedirs(dest_folder)
                            log_message(f"Pasta criada: {folder}")

                        new_path = os.path.join(dest_folder, file)
                        shutil.move(file_path, new_path)
                        log_actions.append((file_path, new_path))
                        log_message(f"Movido: {file} → {folder}")
                        break

        messagebox.showinfo("Sucesso", "Arquivos organizados com sucesso!")
        log_message("Organização concluída.\n")

    except Exception as e:
        messagebox.showerror("Erro", f"Ocorreu um erro: {e}")
        log_message(f"Erro: {e}")

# Função para desfazer a organização
def undo_organization():
    if not log_actions:
        log_message("Nenhuma organização recente para desfazer.")
        return

    base_path = folder_path.get()
    if not base_path:
        log_message("Nenhuma pasta selecionada.")
        return

    try:
        # Reverte os arquivos para o local original
        for src, dest in reversed(log_actions):
            if os.path.exists(dest):
                shutil.move(dest, src)
        log_message("Arquivos retornaram para a pasta original.")

        # Remove pastas vazias
        for item in os.listdir(base_path):
            item_path = os.path.join(base_path, item)
            if os.path.isdir(item_path):
                try:
                    os.rmdir(item_path)
                    log_message(f"Pasta removida: {item}")
                except OSError:
                    pass  # Ignora se a pasta não estiver vazia

        log_actions.clear()
        log_message("Organização desfeita e pastas vazias removidas.\n")
        messagebox.showinfo("Desfeito", "Organização desfeita com sucesso!")

    except Exception as e:
        messagebox.showerror("Erro", f"Ocorreu um erro ao desfazer: {e}")
        log_message(f"Erro ao desfazer: {e}")

# Função para abrir a pasta atual
def open_folder():
    path = folder_path.get()
    if not path:
        messagebox.showwarning("Aviso", "Selecione uma pasta primeiro.")
        return
    os.startfile(path)

# ===================== Interface =====================

root = tk.Tk()
root.title("Organizador de Arquivos Pro")
root.geometry("720x500")
root.resizable(False, False)
root.configure(bg="#121212")

folder_path = tk.StringVar()

# Frame superior
frame_top = tk.Frame(root, bg="#121212")
frame_top.pack(pady=20)

tk.Label(frame_top, text="Selecione a pasta para organizar:",
         bg="#121212", fg="white", font=("Segoe UI", 12)).pack()

entry = tk.Entry(frame_top, textvariable=folder_path,
                 width=60, bg="#1E1E1E", fg="white", relief="flat")
entry.pack(pady=5, ipady=4)

tk.Button(frame_top, text="Selecionar Pasta", command=select_folder,
          bg="#2D2D2D", fg="white", relief="flat", width=20, height=1).pack(pady=5)

# Frame dos botões principais
frame_buttons = tk.Frame(root, bg="#121212")
frame_buttons.pack(pady=10)

tk.Button(frame_buttons, text="Organizar Arquivos", command=organize_files,
          bg="#0078D7", fg="white", relief="flat", width=20, height=2).grid(row=0, column=0, padx=10)

tk.Button(frame_buttons, text="Desfazer Organização", command=undo_organization,
          bg="#E81123", fg="white", relief="flat", width=20, height=2).grid(row=0, column=1, padx=10)

tk.Button(frame_buttons, text="Abrir Pasta", command=open_folder,
          bg="#2D7D46", fg="white", relief="flat", width=20, height=2).grid(row=0, column=2, padx=10)

# Caixa de log
frame_log = tk.Frame(root, bg="#121212")
frame_log.pack(pady=15, fill="both", expand=True)

tk.Label(frame_log, text="Log de ações:", bg="#121212",
         fg="white", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=10)

log_box = scrolledtext.ScrolledText(frame_log, width=85, height=12,
                                    bg="#1E1E1E", fg="white",
                                    font=("Consolas", 10), relief="flat", state='disabled')
log_box.pack(padx=10, pady=5, fill="both", expand=True)

# Rodapé
tk.Label(root, text="Desenvolvido por Felipe Bertram",
         bg="#121212", fg="#888", font=("Segoe UI", 9)).pack(side="bottom", pady=10)

root.mainloop()
