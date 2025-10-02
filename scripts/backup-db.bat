@echo off
set TIMESTAMP=%date:~-4,4%%date:~-10,2%%date:~-7,2%_%time:~0,2%%time:~3,2%%time:~6,2%
set BACKUP_FILE=db\backups\backup_%TIMESTAMP%.sql
echo Backing up database to %BACKUP_FILE%
pg_dump -U postgres innovation_engine > %BACKUP_FILE%
echo ? Backup complete
