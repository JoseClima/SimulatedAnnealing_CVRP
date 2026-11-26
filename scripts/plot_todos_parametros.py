import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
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

def gerar_grafico_barras(param_col, exp_prefix, xlabel, output_filename, extrair_numero_da_tag=False, filtro_min=None):
    arquivos = glob.glob("results/csv/*_summary.csv")
    if not arquivos: return
    dfs = [pd.read_csv(f) for f in arquivos]
    df = pd.concat(dfs, ignore_index=True)
    
    df = df[df['experiment'].str.startswith(exp_prefix, na=False)] 
    if df.empty: return

    if extrair_numero_da_tag:
        df['param_valor'] = df['experiment'].str.extract(r'(\d+)').astype(float)
    else:
        if param_col not in df.columns:
            print(f"[!] Coluna {param_col} nao encontrada.")
            return
        df['param_valor'] = df[param_col].astype(str)

    if filtro_min is not None and param_col in df.columns:
        df = df[df[param_col] >= filtro_min]

    if df.empty:
        print(f"[!] Nenhum dado restante apos o filtro para {xlabel}.")
        return

    bins = [0, 45, 65, 10000]
    labels = ['20-45 clientes', '46-65 clientes', '> 65 clientes']
    df['faixa_tamanho'] = pd.cut(df['num_clients'], bins=bins, labels=labels)

    resumo = df.groupby(['faixa_tamanho', 'param_valor'], observed=False).agg(
        custo_inicial=('initial_solution_cost', 'mean'),
        custo_sa=('mean_cost', 'mean')
    ).reset_index().dropna()

    fig, axes = plt.subplots(1, 3, figsize=(15, 5.5), sharey=False)
    fig.suptitle(f'Impacto de {xlabel} e do Tamanho da Instância na Melhoria do SA', fontsize=14, fontweight='bold')

    for i, ax in enumerate(axes):
        faixa = labels[i]
        dados_faixa = resumo[resumo['faixa_tamanho'] == faixa].copy()
        
        if dados_faixa.empty:
            ax.set_visible(False)
            continue

        dados_faixa['ordem'] = dados_faixa['param_valor'].apply(parse_valor)
        dados_faixa = dados_faixa.sort_values('ordem')

        x = np.arange(len(dados_faixa))
        width = 0.35
        vals = dados_faixa['param_valor'].astype(str)
        
        ax.bar(x - width/2, dados_faixa['custo_inicial'], width, label='Inicial', color='#d9534f', edgecolor='black')
        ax.bar(x + width/2, dados_faixa['custo_sa'], width, label='SA', color='#5cb85c', edgecolor='black')

        ax.set_title(faixa, fontsize=11)
        ax.set_xticks(x)
        ax.set_xticklabels(vals, rotation=45)
        ax.set_xlabel(xlabel, fontsize=10)
        ax.set_ylabel('Custo Médio', fontsize=11)
        
        ax.grid(axis='y', linestyle='--', alpha=0.7)
        ax.set_ylim(0, dados_faixa['custo_inicial'].max() * 1.15)

    handles, labels_legenda = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels_legenda, loc='upper right', bbox_to_anchor=(0.99, 0.9), fontsize=11)

    plt.tight_layout(rect=[0, 0, 0.95, 1])
    plt.savefig(f"results/solucoes/{output_filename}", bbox_inches="tight")
    plt.close()
    print(f"[OK] {output_filename} gerado.")

if __name__ == "__main__":
    gerar_grafico_barras('final_temp', 'C_tf', 'Temperatura Final (Tf)', 'grafico_tf.pdf', filtro_min=0.01)
    gerar_grafico_barras('decay_rate', 'B_d', 'Taxa de Resfriamento (α)', 'grafico_alpha.pdf')
    gerar_grafico_barras('nearest_fraction', 'E_n', 'Fração de Vizinhos (k)', 'grafico_k.pdf')
    gerar_grafico_barras(None, 'markov_', 'Cadeia de Markov (L)', 'grafico_L.pdf', extrair_numero_da_tag=True)