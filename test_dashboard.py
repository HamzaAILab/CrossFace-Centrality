"""Offline checks for the preset boundary and custom calculation."""
import json
from unittest.mock import patch
import pytest
import dashboard as d


def test_all_table_3_presets():
    with patch.object(d,'live',side_effect=AssertionError('Unexpected live calculation')):
        for name, item in d.PAPER.items():
            for b in range(1,11):
                result=d.run(dict(d.DEFAULTS,dataset=name,beta=b))
                assert result['source']=='paper'
                assert result['ranks']==item['ranks']
                assert result['tau']['CF']==item['curves']['CF'][b-1]


def test_custom_settings():
    for key,value in [('beta',11),('steps',9),('trials',50),('seed',0),('model','sir')]:
        assert not d.match_published(dict(d.DEFAULTS,dataset='Jazz',**{key:value}))
    assert d.display_indices(dict(a=-1,b=1))==dict(a=85,b=94)
    with pytest.raises(ValueError):
        d.run(dict(d.DEFAULTS,dataset='Email',steps=0))


def test_custom_csv():
    result=d.run(dict(d.DEFAULTS,dataset='CSV',trials=5,csv='source,target\n1,2\n2,3\n3,4\n4,5\n5,1'))
    assert result['source']=='live' and result['counts']==[0,5,0]
    assert result['tau']['CF']==0
    json.dumps(result,allow_nan=False)


def test_topology_and_browser():
    assert d.TOKEN in d.html_page() and d.TOKEN not in d.html_page(True)
    for name,v in d.PAPER.items():
        assert set(v['ranks']['CF']) <= {row[0] for row in v['graph']['nodes']}
        assert set(v['curves'])==set(v['ranks'])
