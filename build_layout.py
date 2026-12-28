"""Generate a second standalone Weasel schema without duplicating engine data."""
from pathlib import Path

def vertical_schema(horizontal):
    result=horizontal
    for before,after in (
        ('  schema_id: mortis_ziranma_huishou\n','  schema_id: mortis_ziranma_huishou_vertical\n'),
        ('  name: 墨然回首·横排\n','  name: 墨然回首·竖排\n'),
        ('  horizontal: true\n','  horizontal: false\n'),
        ('    type: horizontal\n','    type: vertical\n'),
        ('    candidate_spacing: 21\n','    candidate_spacing: 8\n')):
        if result.count(before)!=1:
            raise ValueError(f'横排模板中应有且仅有一行 {before!r}')
        result=result.replace(before,after)
    return '# 自动生成：请修改横排主方案后运行 python build_layout.py\n'+result

def generate(out):
    text=vertical_schema((out/'mortis_ziranma_huishou.schema.yaml').read_text('utf8'))
    (out/'mortis_ziranma_huishou_vertical.schema.yaml').write_text(text,'utf8',newline='\n')

if __name__=='__main__':
    generate(Path(__file__).resolve().parent/'package')
