"""Run with Abaqus Python (2.7 or 3):
    abaqus python extract_abaqus.py model.odb history.csv
"""
from __future__ import print_function
import sys
from odbAccess import openOdb


def main(odb_path, out):
    odb = openOdb(odb_path, readOnly=True)
    series = {}
    for region in odb.steps['IMPACT'].historyRegions.values():
        for name, hist in region.historyOutputs.items():
            data = hist.data
            if name.startswith('CFN3'):
                series['force'] = data
            elif name in ('U3', 'ALLKE', 'ALLIE', 'ALLAE'):
                series[name] = data
    odb.close()
    maps = dict((k, dict(v)) for k, v in series.items())
    with open(out, 'w') as fh:
        fh.write('time,disp,force,ke,ie,hg\n')
        for t, u in series['U3']:
            row = [t, -u, abs(maps['force'].get(t, float('nan')))]
            row += [maps[k].get(t, float('nan')) for k in ('ALLKE', 'ALLIE', 'ALLAE')]
            fh.write(','.join('%.8g' % x for x in row) + '\n')
    print('wrote', out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
