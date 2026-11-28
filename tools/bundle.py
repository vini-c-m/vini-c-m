"""Package the review artifact, excluding environments, raw research and tools binaries."""
import json
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parents[1]

def source_files():
    files=[]
    for prefix in ['assets','scripts','tests','docs','design','.github','tools','data']:
        files.extend(p for p in (ROOT/prefix).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    files.extend(ROOT/p for p in ['README.md','profile.json','.gitignore','THIRD_PARTY_NOTICES.md','requirements-design.txt'])
    return sorted(files)

def main():
    (ROOT/'docs/FILES.md').write_text('# Inventário da entrega refinada\n\nArquivos da implementação existente após a segunda rodada de refinamento. A primeira entrega foi preservada no pacote original. Nenhum arquivo de outro repositório foi modificado. Ambientes virtuais, downloads auxiliares e pesquisa bruta não fazem parte do pacote. Consulte AUDIT.md para o escopo das alterações desta rodada.\n\n'+''.join(f'- `{p.relative_to(ROOT).as_posix()}`\n' for p in source_files() if p.name!='FILES.md')+'\nAs prévias PNG, GIF e HTML estão em `preview/`, incluídas somente no pacote de avaliação e ignoradas pelo Git. `docs/FILES.md` é este inventário.\n',encoding='utf-8')
    output=ROOT/'purple-gold-profile-refined-review.zip'
    files=source_files()+[p for p in (ROOT/'preview').iterdir() if p.suffix in ('.png','.gif','.html')]
    with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path,'vini-c-m/'+path.relative_to(ROOT).as_posix())
    print(f'{output.name}: {len(files)} files, {output.stat().st_size} bytes')

if __name__=='__main__':main()
