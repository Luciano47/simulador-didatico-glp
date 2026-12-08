"""
SIMULADOR DIDÁTICO DE PLANTA DE GLP — Python 3
ATENÇÃO:
- Simulação educacional; não controla equipamentos reais.
- Não possui comunicação com PLC, Modbus, OPC UA, GPIO, relés ou redes industriais.
- Valores e lógica são fictícios e NÃO são setpoints para uma instalação real.
- Não use este programa para projetar, operar ou validar uma planta de GLP.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import random

TICK_MS = 1000

class GLPSimulator:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulador didático de planta GLP — NÃO É CONTROLE INDUSTRIAL")
        self.root.geometry("1000x720")
        self.root.minsize(850, 620)

        self.running = True
        self.compressor_on = False
        self.valve_ab = False
        self.valve_inlet_a = False
        self.valve_outlet_b = False
        self.relief_a = False
        self.relief_b = False

        # Variáveis puramente ilustrativas, sem equivalência com uma planta real.
        self.tanks = {
            "A": {"level": 55.0, "pressure": 4.0},
            "B": {"level": 35.0, "pressure": 3.2},
        }
        self.alarm_history = []
        self._level_alarm = {"A": False, "B": False}

        self._build_ui()
        self._refresh()
        self._tick()

    def _build_ui(self):
        banner = ttk.Label(
            self.root,
            text="SIMULAÇÃO DIDÁTICA — NÃO CONECTAR A EQUIPAMENTOS REAIS",
            foreground="#b00020",
            font=("TkDefaultFont", 12, "bold"),
        )
        banner.pack(fill="x", padx=10, pady=(10, 4))

        top = ttk.Frame(self.root, padding=8)
        top.pack(fill="x")
        ttk.Label(top, text="Estado da simulação:").pack(side="left")
        self.state_label = ttk.Label(top, text="Executando", font=("TkDefaultFont", 10, "bold"))
        self.state_label.pack(side="left", padx=6)
        ttk.Button(top, text="Pausar/retomar", command=self.toggle_pause).pack(side="right")
        ttk.Button(top, text="Reiniciar simulação", command=self.reset).pack(side="right", padx=6)

        tanks_frame = ttk.LabelFrame(self.root, text="Tanques de armazenamento virtuais", padding=10)
        tanks_frame.pack(fill="x", padx=10, pady=5)
        self.tank_widgets = {}
        for name in ("A", "B"):
            frame = ttk.LabelFrame(tanks_frame, text=f"Tanque {name}", padding=10)
            frame.pack(side="left", expand=True, fill="both", padx=6)
            level_label = ttk.Label(frame, text="")
            level_label.pack(anchor="w")
            level_bar = ttk.Progressbar(frame, maximum=100, length=300)
            level_bar.pack(fill="x", pady=4)
            pressure_label = ttk.Label(frame, text="")
            pressure_label.pack(anchor="w", pady=3)
            self.tank_widgets[name] = (level_label, level_bar, pressure_label)

        controls = ttk.LabelFrame(self.root, text="Comandos virtuais", padding=10)
        controls.pack(fill="x", padx=10, pady=5)

        self.valve_ab_btn = ttk.Button(controls, command=self.toggle_ab)
        self.valve_ab_btn.grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        self.inlet_btn = ttk.Button(controls, command=self.toggle_inlet)
        self.inlet_btn.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        self.outlet_btn = ttk.Button(controls, command=self.toggle_outlet)
        self.outlet_btn.grid(row=0, column=2, padx=5, pady=5, sticky="ew")
        self.compressor_btn = ttk.Button(controls, command=self.toggle_compressor)
        self.compressor_btn.grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        ttk.Label(
            controls,
            text="Abertura/fechamento afeta somente o modelo matemático da simulação.",
            wraplength=500,
        ).grid(row=1, column=1, columnspan=2, padx=5, pady=5, sticky="w")
        for col in range(3):
            controls.columnconfigure(col, weight=1)

        status = ttk.LabelFrame(self.root, text="Proteções e alarmes simulados", padding=10)
        status.pack(fill="both", expand=True, padx=10, pady=5)
        self.relief_label = ttk.Label(status, text="")
        self.relief_label.pack(anchor="w")
        self.alarm_label = ttk.Label(status, text="Sem alarmes.")
        self.alarm_label.pack(anchor="w", pady=4)
        self.log = tk.Text(status, height=8, wrap="word", state="disabled")
        self.log.pack(fill="both", expand=True, pady=5)

        footer = ttk.Label(
            self.root,
            text="Modelo simplificado e fictício. Não representa termodinâmica, vazões, dimensionamento ou proteção real.",
            foreground="#555555",
            wraplength=950,
        )
        footer.pack(fill="x", padx=10, pady=(0, 10))
        self._update_buttons()

    def add_log(self, message):
        self.alarm_history.insert(0, message)
        self.alarm_history = self.alarm_history[:30]
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.insert("end", "\n".join(self.alarm_history))
        self.log.configure(state="disabled")

    def toggle_pause(self):
        self.running = not self.running
        self.state_label.config(text="Executando" if self.running else "Pausada")
        self.add_log("Simulação retomada." if self.running else "Simulação pausada.")

    def reset(self):
        if not messagebox.askyesno("Reiniciar", "Reiniciar somente a simulação virtual?"):
            return
        self.running = True
        self.compressor_on = False
        self.valve_ab = False
        self.valve_inlet_a = False
        self.valve_outlet_b = False
        self.relief_a = False
        self.relief_b = False
        self.tanks = {"A": {"level": 55.0, "pressure": 4.0},
                      "B": {"level": 35.0, "pressure": 3.2}}
        self._level_alarm = {"A": False, "B": False}
        self.alarm_history = ["Simulação reiniciada."]
        self.state_label.config(text="Executando")
        self._update_buttons()
        self._refresh()

    def toggle_ab(self):
        self.valve_ab = not self.valve_ab
        self.add_log(f"Válvula de interligação A-B {'ABERTA' if self.valve_ab else 'FECHADA'} (virtual).")
        self._update_buttons()

    def toggle_inlet(self):
        self.valve_inlet_a = not self.valve_inlet_a
        self.add_log(f"Válvula de entrada do tanque A {'ABERTA' if self.valve_inlet_a else 'FECHADA'} (virtual).")
        self._update_buttons()

    def toggle_outlet(self):
        self.valve_outlet_b = not self.valve_outlet_b
        self.add_log(f"Válvula de saída do tanque B {'ABERTA' if self.valve_outlet_b else 'FECHADA'} (virtual).")
        self._update_buttons()

    def toggle_compressor(self):
        if not self.compressor_on:
            # Intertravamento demonstrativo, não utilizável como proteção real.
            if self.tanks["A"]["level"] >= 90 or self.tanks["B"]["level"] >= 90:
                self.add_log("PARTIDA BLOQUEADA na simulação: nível virtual alto.")
                messagebox.showwarning("Intertravamento virtual", "Partida bloqueada pelo modelo didático.")
                return
            if self.relief_a or self.relief_b:
                self.add_log("PARTIDA BLOQUEADA na simulação: alívio virtual ativo.")
                messagebox.showwarning("Intertravamento virtual", "Partida bloqueada pelo modelo didático.")
                return
        self.compressor_on = not self.compressor_on
        self.add_log(f"Compressor virtual {'LIGADO' if self.compressor_on else 'DESLIGADO'}.")
        self._update_buttons()

    def _update_buttons(self):
        self.valve_ab_btn.config(text=f"Interligação A-B: {'ABERTA' if self.valve_ab else 'FECHADA'}")
        self.inlet_btn.config(text=f"Entrada tanque A: {'ABERTA' if self.valve_inlet_a else 'FECHADA'}")
        self.outlet_btn.config(text=f"Saída tanque B: {'ABERTA' if self.valve_outlet_b else 'FECHADA'}")
        self.compressor_btn.config(text=f"Compressor: {'LIGADO' if self.compressor_on else 'DESLIGADO'}")

    def _tick(self):
        if self.running:
            self._simulate_step()
            self._refresh()
        self.root.after(TICK_MS, self._tick)

    def _simulate_step(self):
        a, b = self.tanks["A"], self.tanks["B"]

        # Dinâmica arbitrária para demonstrar tendências, não física real.
        if self.valve_inlet_a:
            a["level"] = min(100.0, a["level"] + 0.25)
            a["pressure"] = min(9.0, a["pressure"] + 0.025)
        if self.valve_outlet_b:
            b["level"] = max(0.0, b["level"] - 0.20)
            b["pressure"] = max(0.5, b["pressure"] - 0.015)

        if self.valve_ab:
            delta = (a["pressure"] - b["pressure"]) * 0.04
            a["pressure"] -= delta
            b["pressure"] += delta
            level_delta = (a["level"] - b["level"]) * 0.005
            a["level"] -= level_delta
            b["level"] += level_delta

        if self.compressor_on:
            a["pressure"] = min(10.0, a["pressure"] + 0.06)
            b["pressure"] = max(0.5, b["pressure"] - 0.035)

        # Alívio é apenas um indicador visual fictício; não modela descarga segura.
        old_a, old_b = self.relief_a, self.relief_b
        self.relief_a = a["pressure"] >= 8.0
        self.relief_b = b["pressure"] >= 8.0
        if self.relief_a:
            a["pressure"] = max(7.8, a["pressure"] - 0.08)
        if self.relief_b:
            b["pressure"] = max(7.8, b["pressure"] - 0.08)

        if self.relief_a and not old_a:
            self.add_log("ALARME VIRTUAL: alívio indicado no tanque A; compressor desligado.")
            self.compressor_on = False
        if self.relief_b and not old_b:
            self.add_log("ALARME VIRTUAL: alívio indicado no tanque B; compressor desligado.")
            self.compressor_on = False

        for name, tank in self.tanks.items():
            # Alarme por transição: registra uma vez quando o nível entra na
            # faixa alta, e não a cada segundo enquanto ele continua alto.
            level_high = tank["level"] >= 95
            if level_high and not self._level_alarm[name]:
                self.compressor_on = False
                self.add_log(f"ALARME VIRTUAL: nível muito alto no tanque {name}; compressor desligado.")
            self._level_alarm[name] = level_high
            tank["level"] = max(0.0, min(100.0, tank["level"]))
            tank["pressure"] = max(0.0, tank["pressure"])

    def _refresh(self):
        for name, (level_label, level_bar, pressure_label) in self.tank_widgets.items():
            tank = self.tanks[name]
            level_label.config(text=f"Nível ilustrativo: {tank['level']:.1f}%")
            level_bar["value"] = tank["level"]
            pressure_label.config(text=f"Pressão ilustrativa: {tank['pressure']:.2f} unidades fictícias")
        self.relief_label.config(
            text=f"Alívio virtual — tanque A: {'ATIVO' if self.relief_a else 'inativo'} | "
                 f"tanque B: {'ATIVO' if self.relief_b else 'inativo'}"
        )
        active = []
        if self.relief_a:
            active.append("Alívio virtual A ativo")
        if self.relief_b:
            active.append("Alívio virtual B ativo")
        if any(t["level"] >= 95 for t in self.tanks.values()):
            active.append("Nível virtual alto")
        self.alarm_label.config(text=("ALARMES: " + " | ".join(active)) if active else "Sem alarmes ativos.")
        self._update_buttons()


def main():
    root = tk.Tk()
    try:
        ttk.Style().theme_use("clam")
    except tk.TclError:
        pass
    GLPSimulator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
