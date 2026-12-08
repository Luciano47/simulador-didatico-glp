# Simulador Didático de Planta de GLP

Simulador educacional de planta de GLP em Python/Tkinter: dois tanques virtuais (A e B), válvulas de interligação, entrada e saída, compressor virtual com intertravamento didático e alívio virtual. Não controla equipamentos reais.

## Como rodar

```bash
python3 simulador_glp1.py
```

Precisa de ambiente com tela (Tkinter, nativo do Python).

## Correções nesta versão

- **O programa nem abria:** a montagem da tela usava o próprio objeto do simulador como "janela mãe" dos controles, e o Tkinter quebrava logo na primeira etiqueta. Corrigido para usar a janela principal — testado abrindo a janela de verdade
- **Alarme de nível alto repetia a cada segundo**, enchendo o histórico e apagando os outros registros. Agora ele registra uma vez, quando o nível entra na faixa alta

## Estrutura

- `simulador_glp1.py` — programa completo (classe `GLPSimulator`)
