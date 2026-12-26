systemctl --user daemon-reload
systemctl --user restart flask-hello.service
systemctl --user status flask-hello.service


#~/.config/systemd/user/flask-hello.service
#~/.config/systemd/user/flask-hello-firefox.service

# Fix missing variables


mkdir -p ~/.config/systemd/user
systemctl --user daemon-reload
systemctl --user enable --now flask-hello.service
systemctl --user start flask-hello-browser.service


## Check status and logs
systemctl --user status flask-hello.service
journalctl --user -u flask-hello.service -f

journalctl --user -u flask-hello-browser.service -b # Check that flask ahs started


# Check the status
systemctl --user status flask-hello.service
systemctl --user status flask-hello-browser.service


#/home/cabin1/.config/systemd/user -> path to service configs




mkdir -p ~/.config/systemd/user
systemctl --user daemon-reload
systemctl --user enable --now flask-hello.service
systemctl --user start flask-hello-browser.service


## Check status and logs
systemctl --user status flask-hello.service
journalctl --user -u flask-hello.service -f

journalctl --user -u flask-hello-browser.service -b # Check that flask ahs started


# Check the status
systemctl --user status flask-hello.service
systemctl --user status flask-hello-browser.service


#/home/cabin1/.config/systemd/user -> path to service configs