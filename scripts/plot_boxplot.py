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

def gerar_boxplot(param_col, exp_prefix, xlabel, output_filename, extrair_da_tag=False, filtro_min=None):
    arquivos = glob.glob("results/csv/*_summary.csv")
    if not arquivos: return
    dfs = [pd.read_csv(f) for f in arquivos]
    df = pd.concat(dfs, ignore_index=True)
        
    df = df[df['experiment'].str.startswith(exp_prefix, na=False)] 
    if df.empty: return

    if filtro_min is not None and param_col and param_col in df.columns:
        df = df[df[param_col] >= filtro_min]

    if df.empty:
        print(f"[!] Nenhum dado restante apos o filtro para {xlabel}.")
        return

    if extrair_da_tag:
        df['param_valor'] = df['experiment'].str.extract(r'(\d+)').astype(float)
    else:
        if param_col not in df.columns: return
        df['param_valor'] = df[param_col].astype(str)

    valores = sorted(df['param_valor'].unique(), key=parse_valor)
    dados = [df[df['param_valor'] == v]['mean_vs_optimal_pct'].dropna().values for v in valores]

    fig, ax = plt.subplots(figsize=(8, 5))
    
    ax.boxplot(dados, patch_artist=True, 
               boxprops=dict(facecolor='#a1c9f4', color='black'),
               medianprops=dict(color='red', linewidth=2))
    
    ax.set_xticks(range(1, len(valores) + 1))
    ax.set_xticklabels(valores, rotation=45)
    
    ax.set_title(f'Distribuição do Gap ao Ótimo para diferentes {xlabel}', fontsize=13, fontweight='bold')
    ax.set_xlabel(xlabel, fontsize=11)
    ax.set_ylabel('Gap Médio ao Ótimo (%)', fontsize=11)
    ax.grid(axis='y', linestyle='--', alpha=0.7)
    
    plt.tight_layout()
    plt.savefig(f"results/solucoes/boxplot_{output_filename}", bbox_inches='tight')
    plt.close()
    print(f"[OK] boxplot_{output_filename} gerado.")

if __name__ == "__main__":
    gerar_boxplot('initial_temp', 'A_T', 'Temperatura Inicial (T0)', 't0.pdf')
    gerar_boxplot('final_temp', 'C_tf', 'Temperatura Final (Tf)', 'tf.pdf', filtro_min=0.01)
    gerar_boxplot('decay_rate', 'B_d', 'Taxa de Resfriamento (α)', 'alpha.pdf')
    gerar_boxplot('max_iterations', 'D_it', 'Limite de Níveis (Nmax)', 'nmax.pdf')
    gerar_boxplot('nearest_fraction', 'E_n', 'Fração de Vizinhos (k)', 'k.pdf')
    gerar_boxplot(None, 'markov_', 'Cadeia de Markov (L)', 'L.pdf', extrair_da_tag=True)