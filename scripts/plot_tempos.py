import pandas as pd
import matplotlib.pyplot as plt
import glob
from fractions import Fraction

def parse_valor(x):
    try:
        return float(Fraction(str(x)))
    except:
        try:
            return float(x)
        except:
            return str(x)

def gerar_grafico_tempo(param_col, exp_prefix, xlabel, output_filename, extrair_tag=False, filtro_min=None):
    arquivos = glob.glob("results/csv/*_summary.csv")
    if not arquivos: return
    dfs = [pd.read_csv(f) for f in arquivos]
    df = pd.concat(dfs, ignore_index=True)
    
    df = df[df['experiment'].str.startswith(exp_prefix, na=False)] 
    if df.empty: return

    if filtro_min is not None and param_col in df.columns:
        df = df[df[param_col] >= filtro_min]

    if df.empty: return

    if extrair_tag:
        df['x_val'] = df['experiment'].str.extract(r'(\d+)').astype(float)
    else:
        if param_col not in df.columns: return
        df['x_val'] = df[param_col]

    # Agrupa para pegar a média do tempo para cada valor do parâmetro
    resumo = df.groupby('x_val')['mean_time_s'].mean().reset_index()
    resumo['ordem'] = resumo['x_val'].apply(parse_valor)
    resumo = resumo.sort_values('ordem')

    x_vals = resumo['x_val'].astype(str)
    y_vals = resumo['mean_time_s']
    max_time = y_vals.max()

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(x_vals, y_vals, marker='o', linestyle='-', color='#337ab7', linewidth=2, markersize=8)
    
    for i, row in resumo.iterrows():
        ax.text(str(row['x_val']), row['mean_time_s'] + (max_time * 0.03), 
                f'{row["mean_time_s"]:.2f}s', ha='center', va='bottom')

    ax.set_title(f'Tempo de Execução em relação a {xlabel}', fontsize=13, fontweight='bold')
    ax.set_xlabel(xlabel, fontsize=11)
    ax.set_ylabel('Tempo Médio (s)', fontsize=11)
    ax.grid(True, linestyle='--', alpha=0.7)
    ax.set_ylim(0, max_time * 1.15)
    plt.xticks(rotation=45)
    
    plt.tight_layout()
    plt.savefig(f"results/solucoes/{output_filename}", bbox_inches="tight")
    plt.close()
    print(f"[OK] {output_filename} gerado.")

if __name__ == "__main__":
    gerar_grafico_tempo('initial_temp', 'A_T', 'Temperatura Inicial (T0)', 'tempo_t0.pdf')
    gerar_grafico_tempo('final_temp', 'C_tf', 'Temperatura Final (Tf)', 'tempo_tf.pdf', filtro_min=0.01)
    gerar_grafico_tempo('decay_rate', 'B_d', 'Taxa de Resfriamento (α)', 'tempo_alpha.pdf')
    gerar_grafico_tempo('max_iterations', 'D_it', 'Limite de Níveis (Nmax)', 'tempo_nmax.pdf')
    gerar_grafico_tempo('nearest_fraction', 'E_n', 'Fração de Vizinhos (k)', 'tempo_k.pdf')
    gerar_grafico_tempo(None, 'markov_', 'Cadeia de Markov (L)', 'tempo_L.pdf', extrair_tag=True)