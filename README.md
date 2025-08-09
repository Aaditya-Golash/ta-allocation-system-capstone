# Team 7 Project
Below is a directory map of the project with brief explanations of the contents

```
.
├── app                     # folder that contains our web app
│   ├── backend             # the backend flask files
│   │   ├── blueprints      # contains the blueprints for the pages and routes
│   │   │   ├── ...         # the various different blueprints and their related code goes here. TODO backend services might need their own folder
│   │   │   └── routes.py   # defines the routes for the app
│   │   ├── forms           # contains forms that the app uses
│   │   │   └── ...
│   │   ├── tests           # folder that contains test for code
│   │   │   └── ...         # each module should have its own test code
│   │   └── __init__.py     
│   ├── static              # folder contains css, images, javascript, and uploads
│   │   ├── css             # folder containing css files
│   │   │    └── ...  
│   │   ├── csv templates   # folder contains the csv template for upload
│   │   │    └── ...         
│   │   ├── images          # folder containing static images in the app
│   │   │    └── ...         
│   │   ├── js              # folder containing javascript functions
│   │   │    ├── __test__   # folder contains all of the tests for javascript functions
│   │   │    │   └── ...
│   │   │    └── ...        
│   │   └── uploads         
│   │        └── ...        
│   ├── templates           # folder contains the html templates for the site
│   │   └── ...             # further file subfoldering, each user gets a subfolder as well as any grouped components                       
│   ├── __init__.py                       
│   ├── export.py           
│   ├── extensions.py        
│   ├── models.py           # contains the database model   
│   └── seed.py             # script that seeds the database 
├── nginx                   # contains info about the reverse proxy
│   ├── default.conf        # default configuration for reverse proxy
│   └── Dockerfile          # Dockerfile that tells docker what to do
├── .dockerignore           # Tells Docker what files to ignore
├── .env                    # secret, local variables. DO NOT UPLOAD TO GITHUB
├── .gitattributes          # attributes that tell git how to handle certain files
├── .gitignore              # tells git what to not include in commits/pushes
├── docker-compose.yaml     # docker compose that initializes docker
├── Dockerfile              # Dockerfile that tells docker what to do
├── installation_and_use... # A guide for the installation and use of this app
├── LICENSE                 # The license for this project 
├── pytest.ini              
├── package-lock.json       # requirements for the vitest testing
├── package.json                
├── README.md               # README (you're reading this, hello!)
├── requirements.txt        # python dependencies
├── run.py                  # python file that starts the project
└── vitest.config.mjs       # configures vitest testing environment
```