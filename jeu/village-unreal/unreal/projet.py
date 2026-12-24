# -*- coding: utf-8 -*-
"""Crée le projet Unreal vide, bien réglé (Python ordinaire, pas celui d'Unreal) :  python projet.py "<dossier où créer le projet>" 5.6
Le numéro est la version d'Unreal installée (deux chiffres)."""
import sys, os, json
d, v = sys.argv[1], sys.argv[2]; os.makedirs(os.path.join(d, 'Config'), exist_ok=True); os.makedirs(os.path.join(d, 'Content', 'Brumeval'), exist_ok=True)
json.dump({'FileVersion':3, 'EngineAssociation':v, 'Category':'', 'Description':'Le village de Brumeval', 'Plugins':[{'Name':n, 'Enabled':True} for n in ('PythonScriptPlugin', 'EditorScriptingUtilities', 'Interchange', 'InterchangeEditor', 'CsvMetrics')[:4]]}, open(os.path.join(d, 'Brumeval.uproject'), 'w'), indent=1)
open(os.path.join(d, 'Config', 'DefaultEngine.ini'), 'w').write('''[/Script/EngineSettings.GameMapsSettings]
EditorStartupMap=/Game/Brumeval/Niveaux/Village.Village
GameDefaultMap=/Game/Brumeval/Niveaux/Village.Village

[/Script/Engine.RendererSettings]
r.DynamicGlobalIlluminationMethod=1
r.ReflectionMethod=1
r.Lumen.TraceMeshSDFs=1
r.GenerateMeshDistanceFields=True
r.Shadow.Virtual.Enable=1
r.Nanite.ProjectEnabled=True
r.AllowStaticLighting=False
r.VirtualTextures=True
r.AntiAliasingMethod=4
r.DefaultFeature.AutoExposure.ExtendDefaultLuminanceRange=True
r.DefaultFeature.AutoExposure.Bias=0
r.SupportLocalFogVolumes=True
r.VolumetricFog.GridPixelSize=8
r.CustomDepth=1

[/Script/WindowsTargetPlatform.WindowsTargetSettings]
DefaultGraphicsRHI=DefaultGraphicsRHI_DX12
+D3D12TargetedShaderFormats=PCD3D_SM6

[/Script/MacTargetPlatform.MacTargetSettings]
+TargetedRHIs=SF_METAL_SM6

[/Script/Engine.Engine]
bSmoothFrameRate=False
''')
open(os.path.join(d, 'Config', 'DefaultEditor.ini'), 'w').write('''[/Script/UnrealEd.EditorPerformanceSettings]
bThrottleCPUWhenNotForeground=False
''')
open(os.path.join(d, 'Config', 'DefaultGame.ini'), 'w').write('''[/Script/EngineSettings.GeneralProjectSettings]
ProjectName=Brumeval
''')
print('projet créé :', os.path.join(d, 'Brumeval.uproject'))
