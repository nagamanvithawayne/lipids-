if [ ! -d "backup" ]; then
    mkdir backup
    chmod 777 backup
fi

pwd
ls -R

pip install --no-cache-dir -r ./requirements.txt
