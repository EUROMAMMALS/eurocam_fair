INSTALL
=======

The main software that is required is `Virtualenv`, a tool to create isolated Python environments.

In the main directory you need to set up a new Python 3 (be sure that the default Python version of your Operative System is > 3) environment and activate it with the following code.

```bash
    virtualenv venv
    source venv/bin/activate
```

The next steps is to install all the Python libraries need by the different notebooks

```bash
    pip install -r requirements.txt
```

SETTINGS
========

Before launch your first notebook you need to set up information to connect to the database.

You need to copy the `template_setting.ini` file to `setting.ini` and add the needed parameters to the new file

`host` is the url to the database
`user` is your username
`password` is your password
`db` is the name to the database to connect

Following an example (with false parameters) of the final file

```ini
[eurocam_db]
host=myeuromammals.fmach.org
user=myuser
password=myprivate
db=euromam
port=5432
```

RUN
===

Before executing the following commands, ensure that you have enabled the Python virtual environment.

You can run the command to export data by selecting a project

```bash
python script.py -c MYCODE -o /MY/OUTPUT/PATH
```

or you can select by an institute

```bash
python script.py -i MYORG -o /MY/OUTPUT/PATH
```
