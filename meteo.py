import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import folium as fl
import os as o

# importer les données csv

villes_attr = pd.read_csv ('city_attributes.csv', sep = ';')
df_temp = pd.read_csv ('temperature.csv')
df = pd.read_csv ('weather_description.csv')

# nettoyage des données (data cleaning)

    # convertir la colonne datetime en vrai date

df_temp['datetime'] = pd.to_datetime(df_temp['datetime'])

    # remplir les valeurs manquantes par les valeurs précédentes

df_temp = df_temp.ffill()

    # sélection de toutes les colonnes sauf datetime 

cols_villes = df_temp.columns.drop('datetime')

    # conversion de la température en celsium

df_temp[cols_villes] = df_temp[cols_villes] - 273.15

# nettoyage des noms: enlever les espaces et mettre la première lettre en majuscule

df_temp.columns = [c.strip().capitalize() for c in df_temp.columns]
villes_attr.columns = [c.strip().capitalize() for c in villes_attr.columns]

# restructuration (le pivotement): mettre les villes en lignes

df_temp_long = pd.melt(df_temp, id_vars=['Datetime'], var_name='City', value_name='Temperature')

# fusion: liage des fichiers entre eux

df_final = pd.merge(df_temp_long, villes_attr, on='City')

# vérification

print("--- Aperçu du résultat final ---")
print(df_final.head(37))

# calcul de la température moyenne par ville

stats_geo = df_final.groupby('City').agg({'Temperature': 'mean', 'Latitude': 'first'})

# visualisation

plt.figure (figsize = (10,6))
sns.regplot (data = stats_geo, x = 'Latitude', y = 'Temperature', color = 'orange')
plt.title ('relation entre longitude et latitude')
plt.xlabel ('latitude')
plt.ylabel ('température moyenne annuelle')
plt.show()

# création du dossier 

if not o.path.exists ('graphiques_villes'):
    o.makedirs('graphiques_villes')

# liste de toutes les villes uniques

villes = df_final['City'].unique()
print (f"Génération de {len(villes)} graphiques en cours....")
for ville in villes:

    # filtrage des données pour la ville

    data_ville = df_final[df_final ['City'] == ville].sort_values('Datetime')

    # création de la figure

    plt.figure (figsize = (12, 5))

    # tracer les données brutes

    sns.lineplot (data = data_ville, x = 'Datetime', y = 'Temperature', alpha = 0.3, color = 'gray')

    # tracer la moyenne glissante pour voir la tendance sur 7 jours: 24 heures * 7 jours = 168 points

    plt.plot (data_ville['Datetime'], data_ville['Temperature'].rolling(window = 168).mean(), color = 'blue', linewidth = 2)

    # personnalisation

    plt.title (f"Evolution de la température - {ville} ({data_ville['Country'].iloc[0]})")
    plt.xlabel ("Année")
    plt.ylabel ("Température")
    plt.grid (True, linestyle = '--', alpha = 0.7)

    # sauvegarde automatique

    graphiqueV = f"graphiques_villes/evolution_{ville}.png"
    plt.savefig (graphiqueV)

    # fermer la figure pour libérer la mémoire vive

    plt.close()
    print ("les graphiques ont été enregistrés dans le dossier")

# création de la carte centrée sur le monde

carte = fl.Map(location = [20, 0], zoom_start = 2)

# ajout d'un point par ville avec sa température moyenne

stats_villes = df_final.groupby('City').agg({'Temperature': 'mean', 'Latitude': 'first', 'Longitude': 'first'}).reset_index()
for index, row in stats_villes.iterrows():
    fl.CircleMarker (
                        location = [row['Latitude'], row['Longitude']], 
                        radius = 5, 
                        popup = f"{row['City']}: {round(row['Temperature'], 1)}°C", 
                        color = 'red' if row['Temperature'] > 15 else 'blue', 
                        fill = True
    ).add_to(carte)

    # sauvegarde de la carte dans un fichier HTML

    carte.save ('carte_meteo.html')
    print ("la carte a été sauvegardée avec succès")