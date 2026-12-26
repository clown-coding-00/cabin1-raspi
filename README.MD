# Cabin Sensors repo outline
* [hardware](/hardware/)
* helper and utility functions [utils](/utils/)
* Overview and example wiring set up [schematics](/schematics/sensor_wiring.md)
* Example systemd configuration  [service](/service/)
* Tests for debugging / troubleshooting [tests](/tests/)
* Flask application templates 
    * style sheets [templates](/templates/) [style_sheets](/static/)
* Main application [cabin1_sensors_app.py](/cabin1_sensor_app.py)
    * See below for set-up details
* dearpygui dashboard drafts [dpg drafts](/drafts/)




## Set up Instructions

1. Clone the repository 
```
git clone https://github.com/sab-00/cabin1.git
```

2. Create virtual environment 
```
sudo apt install python3-venv
python3 -m venv cabin-env
source cabin-env/bin/activate

```

3. Install requried libraries for MacOS or Linux (Additional libraries may be required)

```
pip3 install -r scripts/requirements.txt
```


4. Ensure the SPI and I2C are enabled for sensors  (may require system reboot)
check that `boot/firmware/config.txt` has both `spi` and `i2c` enabled
```
spidevtparam=i2c=on,i2s=on,spi=on
```
or ensure `spi` and `i2c` are enabled interfaces from the `raspi-config` menu

5. Run the application if no systemctl service is configured
```
flask --app cabin1_sensor_app run --port=5000
```
6. *Optional set up `systemd` service*
[see servicectl setup details](/service/systemctl_setup.md)
-- Restart Service
    ```
    systemctl --user restart flask-hello.service
    ```
-- Check service status
    Check the service status
    ```
    systemctl --user status flask-hello.service
    ```
