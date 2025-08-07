# Installation Guide

This guide will walk you through setting up and running this project using Docker.

## 1. Prerequisites

Before you begin, ensure you have Docker and Docker Compose installed on your system.

- **[Install Docker Desktop](https://www.docker.com/products/docker-desktop/)** for Mac, Windows, or Linux. Docker Compose is included with Docker Desktop.

## 2. Setup

Follow these steps to get your development environment running:

1.  **Clone the repository:**
    
    Make sure to clone the repository onto your machine. 

2. **Setup Local variables**

    You will need to setup your local variables. Create a file named `.env` and place it in the project's root directory. You will need the following variables inside this file:

    ```
    SECRET_KEY=[YOUR_KEY_HERE]
    SECURITY_PASSWORD_SALT=[YOUR_SALT_HERE]
    DB_TEST_NAME=ta_allocation_test

    MYSQL_HOST=mysql-server
    MYSQL_ROOT_PASSWORD=[YOUR_PASSWORD_HERE]
    MYSQL_DATABASE=ta_allocation
    MYSQL_USER=[YOUR_USER_HERE]
    MYSQL_PASSWORD=[YOUR_USER_PASSWORD_HERE]

    MAIL_SERVER=[YOUR_MAIL_SERVER_HERE]
    MAIL_PORT=587
    MAIL_USE_TLS=true
    MAIL_USERNAME=[SYSTEM_EMAIL_HERE]
    MAIL_PASSWORD=[EMAIL_PASSWORD_HERE]
    MAIL_DEFAULT_SENDER=[DEFAULT_SYSTEM_EMAIL_HERE]
    ```

    MYSQL_USER and DB_TEST_NAME should not be changed, and should stay as these values. As for the other variables, you are free to input your own passwords and users. It is arbitrary, as you are setting them here. I would recommend something like "user" for MYSQL_USER.

    For the mail services, set the server and mail settings to match what email you wish the system to use.

    For the salt, it is recommended to get a proper salt string. You can generate one easily by running
    ```
    python import secrets; print(secrets.token_hex(64))
    ```
    in your terminal if you have python installed

3.  **Build and run the application:**
    This command will build the Docker images for the services and start the containers.

    ```bash
    docker-compose up --build
    ```

    If the containers are already built, to start the application, run:

    ```bash
    docker-compose up
    ```

    The initial build might take a few minutes. You will see log output from the services in your terminal.

    >[!IMPORTANT]
    Make sure that you are in the root project directory, `ta-allocation-system-capstone-team-7`, when running the docker-compose. Your Docker will not know what to do if you are not in this directory.

    >[!NOTE]
    You may see the application container, web-1, crash a few times in the terminal logs. This is normal, as the container will restart and fix itself when launching.

## 3. Accessing the Application

Once the containers are up and running, the application will be available in your web browser.

- **URL:** [http://localhost](http://localhost)

You can also manage and view the database via phpmyadmin. To use phpmyadmin, simply go to its route in the browser.

- **URL:** [http://localhost/phpmyadmin](http://localhost/phpmyadmin)

>[!NOTE]
To change the url access for this application (for example, to match the registered domain), change the `server_name` from `localhost` to the proper URL name in nginx's default.conf

## 4. Stopping the Application

To stop the application, press `Ctrl + C` in the terminal where the services are running. You can also stop the containers via the Docker Desktop GUI, or use docker-compose in the terminal:

```bash
docker-compose stop
```

To shut down *AND* remove the containers, run:

```bash
docker-compose down -v
```

# Use Guide

This will guide you in how to use the project.

## 1. Dependency updates

Whenever you add a new dependency to the Python environment (like a new package), you will have to re-start the Docker containers. Here are the steps you should take:

1. **Close the container:**

    Stop your containers using ctrl+c, or stop the container via Docker Desktop. You will then need to run

    ```
    docker-compose down
    ```

    You should see the containers stop gracefully, then disappear entirely after the docker-compose.

    >[!NOTE]
    In the development environment, add `-v` to the end of the command. It is very important to unmount the volumes when you re-build the container, which the -v command specifies. If you do not, the database connections will not act in a predictable way and might introduce bugs. DO NOT unbind the mount in production

2. **Freeze the requirements:**

    You will then need to freeze your requirements so that Docker knows what to install. Simply run

    ```
    pip freeze > requirements.txt
    ```

    This should update the requirements.

    >[!NOTE]
    You should ONLY freeze the requirements in the project's root directory. If you freeze within /app or /backend, it could lead to development environment inconsistencies. Ensure that your path directory is set to the project's root, `ta-allocation-system-capstone-team-7`

3. **Re-build the containers**

    You will now need to re-build your containers. To do this, run

    ```
    docker-compose up --build
    ```

Now, Docker will re-build the environment and include the new packages.

## 2. Updating Files

If you are working on the repository, there are a few things to keep in mind when adding new files or modifying existing files.

You do not have to worry about re-building containers when you update python files: Docker will automatically detect this and re-build the web app for you, so you should be able to see changes made pretty quickly on the web app.

Similarly, because of how our database is implemented, you should not need to rebuild the containers when adding to the database schema or adding seeded data. Since our app creates the database and seeds the data on startup, this automatically happens when Docker re-creates the web app container.

>[!NOTE]
This means that any data that is not part of the seeded data will be flushed from the database. If you are working with your own input data, this data will be lost every time a python file is updated.

## 3. Testing

There is a robust testing suite that accompanies the app to ensure that services and features are functioning as expected. These tests are found within *both* app/backend/tests and app/static/js/\_\_test__. Below is a description of these tests and how to use them

1. **The Tests**

    There are two testing frameworks being used by this system: one for backend functionality and one for frontend. For the backend, this app uses **pytest**. For the frontend, this app uses **vitest**.

    The pytest framework is being set up by conftest.py, which contains fixtures to set up the testing environment when running tests. The tests capture the backend logic, ensuring that the functions and routes are behaving properly.

    Functions are unit tested, ensuring that the outputs returned are behaving appropriately and returning expected data for a variety of inputs

    Full integration tests ensure that routes are working as expected and that the application logic is being orchestrated correctly.

    The vitest framework runs all of the Javascript tests, and ensures that the pages elements are behaving correctly. Tests also ensure that the JavaScript functions are unit tested, and that returned outputs are correct for a variety of inputs.

2. **Requisites for Testing**

    For backend testing, Docker will handle any dependencies. Docker will automatically install pytest for you, so no extra work is required to get backend tests running.

    For frontend testing, there are a few steps to ensure that the testing environment is set up properly:

    2.1. Prerequisites:

    First, ensure that the following prerequisites are installed in your development environment:

    - Node.js: it is recommended to use version 18.0.0 or higher
    - Vite: Your environment should have Vite version 5.0.0 or higher

    2.2. Installation:

    Then, you must install vitest. To do this, use the following command:

    ```bash
    npm install -D vitest
    ```

3. **Running the Tests**
    To run the tests, there are different commands for the two testing frameworks. 

    To run the backend tests, use:

    ```bash
    docker-compose exec web pytest
    ```

    [!NOTE]
    The backend tests ONLY run if the Docker container is running. Before doing tests, make sure that the Docker environment is active and that the containers are built and running.

    To run the frontend tests, use:

    ```bash
    npx vitest
    ```

## 4. Troubleshooting

There might be a few problems that arise when trying to work in the Docker containers. Below are some common issues and how to fix them

1. **Containers Do Not Build**

    If your containers do not build, check the logs and Docker Desktop to see what happened. A common error looks like this:

    ```
     > [web dev-envs 1/3] RUN <<EOF (apk update...):
    ' is not an apk command. See 'apk --help'.
    ```

    If you see this, then the Dockerfile is being read and executed Windows-style, when it needs to match the Linux-style of the containers. To fix this, simply visit each Dockerfile in the repository. One is located in the project root, and the other is located in the nginx folder

    ```
    .
    ├── app         
    ├── nginx
    │   ├── default.conf    
    │   └── Dockerfile      <----- !!     
    ├── ...     
    ├── Dockerfile          <----- !!
    ├── ...
    ```

    Open these files. In VSCode, you should see on the bottom right of the screen a little space that says `CLRF`. Click on this, and change it to `LF`, then save the file. Once you do this to both files, Docker will be able to correctly read and execute the files.

2. **Error: Mail Authentication**

    If you see this error pop up, that means that the mail settings in the .env file are not properly set. Either the .env settings are not present, or the information within the .env settings is not valid.

    Ensure that the variables noted in 2.2 of this document are present and that all information matches your email and mail settings.