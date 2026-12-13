# 🌳 GreenShield AI

### AI-Powered Urban Tree Planting & Heat Resilience Planner



<p align="center">

  <img src="https://placehold.co/1200x400/123D32/FFFFFF?text=GreenShield+AI%0ASmarter+Planting.+Cooler+Cities." width="100%" alt="GreenShield AI banner"/>

</p>



<p align="center">

  <b>🌍 Making cities greener, cooler, and more sustainable with AI and geospatial intelligence.</b>

</p>



<p align="center">

  <img src="https://img.shields.io/badge/Python-3.x-blue?logo=python"/>

  <img src="https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit"/>

  <img src="https://img.shields.io/badge/AI-Driven-8A2BE2"/>

  <img src="https://img.shields.io/badge/GIS-Geospatial-228B22"/>

  <img src="https://img.shields.io/badge/Project-Hackathon-orange"/>

</p>



---



## 🌍 The Vision



Cities are growing, temperatures are rising, and green spaces are disappearing.



But what if we could use Artificial Intelligence and satellite data to identify exactly where urban trees could make the biggest difference?



**GreenShield AI** is an intelligent urban planning platform that analyzes population distribution, vegetation, land cover, and environmental indicators to identify and prioritize potential tree-planting locations.



Starting with Kathmandu Valley, Nepal, our mission is to transform urban greening from guesswork into data-driven decision-making.



<p align="center">

  <img src="https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=1100" width="100%" alt="Lush green forest"/>

</p>



## 💡 What GreenShield AI Does



GreenShield AI combines geospatial analysis and AI-assisted prioritization to help answer one important question:



> **Where should a city plant trees first to maximize potential environmental and social benefits?**



The platform transforms geographic information into visual insights that can help planners identify underserved green spaces and explore potential urban greening opportunities.



---



## ✨ Key Features



### 🗺️ 1. Interactive Urban Intelligence Map

Explore geographic information through an interactive GIS map.



- Visualize planning grid cells.

- Explore geographic patterns.

- Identify potential planting opportunities.

- Examine environmental and population indicators.

- Navigate different areas of Kathmandu Valley.



<p align="center">

  <img src="docs/images/interactive-map.png" width="90%" alt="GreenShield interactive map"/>

</p>



### 🤖 2. AI-Assisted Planting Prioritization



Use available environmental and population indicators to identify areas that may deserve greater tree-planting attention.



- Spatial priority scoring.

- Population-aware analysis.

- Vegetation-deficit assessment.

- Land-cover-based insights.

- Candidate planting area identification.



<p align="center">

  <img src="https://images.unsplash.com/photo-1511497584788-876760111969?w=1000" width="90%" alt="Green urban vegetation"/>

</p>



### 👥 3. Population Intelligence



Understand how people are distributed across the study area using real population datasets.



- Population distribution analysis.

- Population-aware planning.

- Identification of areas where greening may benefit more residents.

- Spatial population visualization.



### 🌱 4. Land-Cover Intelligence



Analyze land-cover classifications using ESA WorldCover.



- Tree cover.

- Shrubland.

- Grassland.

- Cropland.

- Built-up areas.

- Bare land.

- Water bodies.



<p align="center">

  <img src="https://images.unsplash.com/photo-1472396961693-142e6e269027?w=1000" width="90%" alt="Green landscape"/>

</p>



### 🔥 5. Urban Heat Resilience



Support urban heat analysis and climate-resilience planning through environmental indicators and a framework for integrating satellite-derived surface temperature.



### 📊 6. Environmental Dashboard



Present spatial and environmental insights through a centralized dashboard.



- Planning statistics.

- Dataset information.

- Environmental indicators.

- Spatial summaries.

- Data-quality information.



<p align="center">

  <img src="docs/images/dashboard.png" width="90%" alt="GreenShield dashboard"/>

</p>



### 📍 7. Tree-Planting Opportunity Analysis



Identify candidate areas for further investigation based on available geographic information and planning indicators.



### 🧪 8. Transparent Data Modes



Keep demonstration data separate from real-world analysis.



- DEMO: Demonstration experience.

- PARTIAL: Analysis using available validated real datasets.

- REAL: Reserved for a fully validated real-data pipeline.



---



## 🧠 How It Works



<p align="center">

  <img src="https://placehold.co/1100x500/123D32/FFFFFF?text=DATA+COLLECTION+%E2%86%92+GIS+PROCESSING+%E2%86%92+AI+PRIORITIZATION+%E2%86%92+PLANTING+INSIGHTS" width="100%" alt="GreenShield workflow"/>

</p>



1. **Data Collection:** Gather geographic, population, and land-cover datasets.

2. **Data Validation:** Check geographic coverage, coordinate systems, and data integrity.

3. **Spatial Processing:** Prepare a planning grid and calculate spatial indicators.

4. **AI Prioritization:** Evaluate candidate areas using available indicators.

5. **Visualization:** Display results through interactive maps and dashboards.

6. **Decision Support:** Help planners explore potential tree-planting opportunities.



---



## 🛰️ Real-World Data Sources



GreenShield AI incorporates established geospatial datasets.



| Dataset | Application |

|---|---|

| Kathmandu Valley boundary | Study-area definition |

| WorldPop Nepal | Population distribution |

| ESA WorldCover 2021 v200 | Land-cover classification |



The project maintains dataset metadata and validation information to distinguish real observations from demonstration data.



---



## 🛠️ Technology Stack



<p align="center">

  <img src="https://skillicons.dev/icons?i=python,git,github,vscode" alt="Technology stack"/>

</p>



| Technology | Purpose |

|---|---|

| Python | Core application |

| Streamlit | Interactive web interface |

| Folium | Geographic visualization |

| GeoPandas | Vector GIS processing |

| Rasterio | Raster processing |

| Shapely | Geometry operations |

| NumPy | Numerical computation |

| Pandas | Data analysis |

| Scikit-learn | Machine-learning experiments |



---



## 🚀 Run GreenShield AI Locally



### 1. Clone the repository



```bash

git clone https://github.com/hackathonpurpose145/HostelBoys.git

cd HostelBoys

```



### 2. Create a virtual environment



```powershell

python -m venv .venv

.venv\Scripts\Activate.ps1

```



### 3. Install dependencies



```bash

pip install -r requirements.txt

```



### 4. Launch the application



```bash

streamlit run app.py

```



Open the local URL shown in your terminal.



---



## 📂 Project Structure



```text

HostelBoys/

│

├── app.py

├── config.py

│

├── modules/

│   ├── data_loader.py

│   ├── boundary_loader.py

│   ├── data_manifest.py

│   ├── raster_processor.py

│   ├── population_processor.py

│   ├── temperature_processor.py

│   ├── vegetation_processor.py

│   ├── landcover_processor.py

│   ├── osm_processor.py

│   └── spatial_processor.py

│

├── models/

├── app_pages/

├── scripts/

├── tests/

│

├── data/

│   ├── demo/

│   ├── metadata/

│   ├── raw/

│   └── processed/

│

├── docs/

│   └── images/

│

├── requirements.txt

└── README.md

```



---



## 🌏 Why It Matters



<p align="center">

  <img src="https://images.unsplash.com/photo-1518005020951-eccb494ad742?w=1000" width="100%" alt="Urban city environment"/>

</p>



GreenShield AI aims to contribute to:



- 🌳 Smarter urban tree-planting decisions.

- 🌡️ Better identification of potential heat-exposure hotspots.

- 👥 More people-centered environmental planning.

- 🌱 Protection and expansion of urban green spaces.

- 🏙️ Climate-resilient and sustainable cities.



Our vision is to make urban greening more strategic, measurable, and accessible.



---



## 👥 Team



**Built by HostelBoys**



Developed as a hackathon project combining artificial intelligence, GIS, and environmental sustainability.



---



## 📜 License



MIT License — see [LICENSE](LICENSE).



---



<p align="center">

  <img src="https://placehold.co/1000x220/123D32/FFFFFF?text=GREENER+CITIES.+HEALTHIER+COMMUNITIES.+A+COOLER+FUTURE." width="100%" alt="GreenShield closing banner"/>

  <br/><br/>

  <b>🌳 GreenShield AI</b>

  <br/>

  <i>Plant smarter. Cool cities. Protect people.</i>

</p>
