# Treadl

This is a monorepo containing the code for the web and mobile front-ends and web API for the Treadl platform.


## Running Treadl locally in development mode

To run Treadl locally, first ensure you have the needed software installed:

- Python (3.12 is currently used)
- Node.js (20.x is currently used)
- Docker (we use this for the Mongo database)
    - It can be installed via the Docker website or your package manager
    - Ensure the Docker service is running
- [Taskfile](https://taskfile.dev) (convenience tool for running tasks)
    - This can be installed using `brew install go-task`

To begin, clone this repository to your computer:

```bash
git clone https://git.wilw.dev/wilw/treadl.git
```

Next, initialise the project by installing dependencies and creating an environment file for the API:

```bash
task init
```

This generates a 'envfile' in your 'api' directory. You can edit this as needed (though the defaults should allow you to at least launch the app). Note: if you run this command again then any changes you made to your `envfile` will be overwritten.

Finally, you can start the API and web UI by running:

```bash
task
```

Note: this command also starts the MongoDB database on port 27017. If the DB is already running, you'll see errors reported, but the API and web will still be launched.

You can now navigate to [http://localhost:8002](http://localhost:8002) to start using the app.

If you pull updates from the repository in the future (e.g. with `git pulll`) you may need to ensure your dependencies are up-to-date before starting the app again. This can be done with:

```bash
task install-deps
```


## Deploying your own version of Treadl

If you'd like to launch your own version of Treadl in a web production environment, follow the steps below. These instructions set-up a basic version of Treadl, and you may want or need to take additional steps for more advanced options.


### 1. Launch a MongoDB cluster/instance

Treadl uses MongoDB as its data store, and this should be setup first. You can either use a commercial hosted offering, or host the database yourself.

Hosted options:

* [MongoDB Atlas](https://www.mongodb.com)
* [DigitalOcean managed MongoDB](https://www.digitalocean.com/products/managed-databases-mongodb)

Self-hosted guides:

* [Creating a MongoDB Replica Set](https://www.linode.com/docs/guides/create-a-mongodb-replica-set)
* [MongoDB official Docker Image](https://hub.docker.com/_/mongo)

Either way, once launched, make a note of the cluster/instance's:

* URI: The database's URI, probably in a format like `mongodb+srv://USERNAME:PASSWORD@host.com/AUTHDATABASE?retryWrites=true&w=majority`
* Database: The name of the database, within your cluster/instance, where you want Treadl to store the data.


### 2. Provision an S3-compatible bucket

Treadl uses S3-compatible object storage for storing assets (e.g. uploaded files). You should create and configure a bucket for Treadl to use.

Hosted options:

* [Amazon S3](https://aws.amazon.com/s3)
* [Linode Object Storage](https://www.linode.com/products/object-storage) - Recommended option.
* [DigitalOcean Spaces](https://www.digitalocean.com/products/spaces)

Self-hosted options:

* [MinIO](https://min.io/download)

Once you have a bucket, generate some access keys for the bucket that will enable Treadl to read from and write to it. Ensure you make a record of the following for later:

* Bucket name: The name of the S3-compatible bucket you created
* Endpoint URL: The endpoint for your bucket. This helps Treadl understand which provider you are using.
* Access key: The "username" or access key for your bucket
* Secret access key: The "password" or secret access key for the bucket

_Note: assets in your bucket should be public. Treadl does not currently used signed requests to access uploaded files._


### 3. Provision the API

The best way to run the web API is to do so via Docker. A `Dockerfile` is provided in the `api/` directory.

Simply build the image and transfer it to your server (or just build it directly on the server, if easier).

Make a copy of the `envfile.template` file included in the `api/` directory into a new file named `envfile` and make changes to this file to suit your needs. For example, you will likely need to:

* Add in the Mongo URI and database into the relevant parts
* Add the S3 detais into the relevant parts
* Add Mailgun connection details (for sending outbound mail)
* Change the app's URL and email addresses

Once ready, you can launch the API by passing in this envfile (assuming you built the image with a name of `treadl-api`):

```shell
$ docker run --env-file envfile -d treadl-api
```

_Note: a reverse proxy (such as Nginx or Traefik) should be running on your server to proxy traffic through to port 8000 on your running Treadl API container._


### 4. Host the front-end

The front-end is formed from static files that can be simply served from a webserver, from a CDN-fronted object store, or anything else.

Before building or hosting the front-end, please copy the `.env.development` file into a new file called `.env.production` and make changes to it as required. For example, you will need to:

* Include the URL of the web API you deployed earlier in the relevant field.
* Include a contact email address.

Then, simply build the app and then deploy the resulting `dist/` directory to a server or storage of your choice:

```shell
$ npx vite build
$ s3cmd cp dist/* s3://my-treadl-ui # Example
```


### 5. Optional extras

**Imaginary server**

To help improve the performance of the app, you may wish to make use of [Imaginary](https://github.com/h2non/imaginary) to crop/resize large images. The web UI is already equipped to handle Imaginary if a server is configured.

To use this feature, simply rebuild the app ensuring that an environment entry is made into `.env.production` that includes `"VITE_IMAGINARY_URL=https://your.imaginaryserver.com"`.

_Note: If this is not set, Treadl will by default fetch the full size images straight from the S3 source._


## Contributions

Contributions to the core project are certainly welcomed. Please [get in touch with the developer](https://wilw.dev) for an invitation to join this repository.
