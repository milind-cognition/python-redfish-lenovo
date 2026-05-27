###
# Copyright Notice:
#
# Copyright 2018 Lenovo Corporation
#
# Licensed under the Apache License, Version 2.0 (the "License"); you may
# not use this file except in compliance with the License. You may obtain
# a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations
# under the License.
###


import sys, os
import argparse
import configparser
import redfish
import traceback
import time


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# HTTP Status Codes
HTTP_OK = 200
HTTP_CREATED = 201
HTTP_ACCEPTED = 202
HTTP_NO_CONTENT = 204
HTTP_BAD_REQUEST = 400
HTTP_UNAUTHORIZED = 401
HTTP_FORBIDDEN = 403
HTTP_NOT_FOUND = 404
HTTP_METHOD_NOT_ALLOWED = 405
HTTP_CONFLICT = 409
HTTP_INTERNAL_SERVER_ERROR = 500
HTTP_SERVICE_UNAVAILABLE = 503

# Common success‑status groups used in response checks
SUCCESS_200_204 = [HTTP_OK, HTTP_NO_CONTENT]
SUCCESS_200_202_204 = [HTTP_OK, HTTP_ACCEPTED, HTTP_NO_CONTENT]
SUCCESS_200_201 = [HTTP_OK, HTTP_CREATED]
SUCCESS_200_202 = [HTTP_OK, HTTP_ACCEPTED]
SUCCESS_200_201_204 = [HTTP_OK, HTTP_CREATED, HTTP_NO_CONTENT]

# Redfish / OData protocol constants
REDFISH_API_PREFIX = '/redfish/v1'
ODATA_ID = '@odata.id'
ODATA_TYPE = '@odata.type'
ODATA_COUNT = 'Members@odata.count'

# Content types
CONTENT_TYPE_JSON = 'application/json'
CONTENT_TYPE_OCTET_STREAM = 'application/octet-stream'

# Login protocol prefix
HTTPS_PREFIX = "https://"

# Default configuration values
DEFAULT_AUTH = "session"
DEFAULT_CAFILE = ""
DEFAULT_TIMEOUT = 30
DEFAULT_CONFIG_FILE = "config.ini"
DEFAULT_SYSTEM_ID = "None"

# Max HTTP headers
MAX_HEADERS = 1000

# Task states
RUNNING_TASK_STATES = ["New", "Pending", "Service", "Starting", "Stopping", "Running", "Cancelling", "Verifying"]
END_TASK_STATES = ["Cancelled", "Completed", "Exception", "Killed", "Interrupted", "Suspended"]

# Progress display constants
FLUSH_BUFFER_SIZE = 100
FLUSH_SLEEP_INTERVAL = 0.1

# ---------------------------------------------------------------------------

# Define global variable
g_AUTH = DEFAULT_AUTH
g_CAFILE = DEFAULT_CAFILE
g_timeout = DEFAULT_TIMEOUT

# Set _MAXHEADERS to avoid header over 100 error
if sys.version_info.major == 2:
    import httplib
    httplib._MAXHEADERS = MAX_HEADERS
else:
    import http.client
    http.client._MAXHEADERS = MAX_HEADERS


def get_system_url(base_url, system_id, redfish_obj):
    """Get ComputerSystem instance URL    
    :params base_url: URL of the Redfish Service Root
    :type base_url: string
    :params system_id: ComputerSystem instance id(None: first instance, All: all instances)
    :type system_id: None or string
    :params redfish_obj: Response from HTTP
    :type redfish_obj: redfish client object
    :returns: returns string URL to ComputerSystem resource
    """
    # Get ServiceRoot resource
    response_base_url = redfish_obj.get(base_url, None)
    if response_base_url.status != HTTP_OK:
        raise Exception("%s response code %s, %s" %(base_url, response_base_url.status, str(response_base_url.dict)))
    # Get ComputerSystemCollection resource
    systems_url = response_base_url.dict["Systems"][ODATA_ID]
    response_systems_url = redfish_obj.get(systems_url, None)
    if response_systems_url.status != HTTP_OK:
        raise Exception("%s response code %s, %s" %(systems_url, response_systems_url.status, str(response_systems_url.dict)))
    count = response_systems_url.dict[ODATA_COUNT]
    Members = response_systems_url.dict["Members"]
    # NOTE: Get the ComputerSystem instance list
    system = []
    if not Members:
        return system
    if system_id == DEFAULT_SYSTEM_ID:
        # Default returns the first instance
        system_url = response_systems_url.dict["Members"][0][ODATA_ID]
        system.append(system_url)
        return system
    elif system_id == "all":
        # Return all system list
        for i in range(response_systems_url.dict[ODATA_COUNT]):
            system_url = response_systems_url.dict["Members"][i][ODATA_ID]
            system.append(system_url)
            return system
    else:
        # Return parameters specify the system
        for system_x_url in Members:
            system_url = system_x_url[ODATA_ID]
            if system_id in system_url:
                system.append(system_url)
                return system
            else:
                return system


def get_system_model(response_base_url, redfish_obj):
    try:
        # Get ComputerSystemCollection resource
        systems_url = response_base_url.dict["Systems"][ODATA_ID]
        response_systems_url = redfish_obj.get(systems_url, None)
        if response_systems_url.status != HTTP_OK:
            raise Exception(
                "%s response code %s, %s" % (systems_url, response_systems_url.status, str(response_systems_url.dict)))
        members = response_systems_url.dict["Members"][0][ODATA_ID]
        response_x_url = redfish_obj.get(members, None)
        model = response_x_url.dict['Model']
        return model
    except Exception as e:
        return ""

def get_extended_error(response_body):
    """Get extended error    
    :params response_body: Response from HTTP
    :type response_body: class 'redfish.rest.v1.RestResponse'
    """
    try:
        expected_dict = response_body.dict
        message_dict = expected_dict["error"]["@Message.ExtendedInfo"][0]
        if "Message" in message_dict:
            message = str(message_dict["Message"])
        else:
            message = str(message_dict["MessageId"])
        return message
    except:
        message = response_body
        return message


def read_config(config_file):
    """Read configuration file infomation    
    :config_file: Configuration file
    :type config_file: string 
    """
    cfg = configparser.ConfigParser()
    try:
        cur_dir = os.path.dirname(os.path.abspath(__file__))
        if os.sep not in config_file:
            config_file = cur_dir + os.sep + config_file

        config_ini_info = {"ip": "", "user": "", "passwd": "", "auth": "", "cafile": "", "timeout": None}
        # Check whether the config file exists
        if os.path.exists(config_file):
            cfg.read(config_file)
            # Get the ConnectCfg info
            config_ini_info["ip"] = cfg.get('ConnectCfg', 'BmcIP')
            config_ini_info["user"] = cfg.get('ConnectCfg', 'BmcUsername')
            config_ini_info["passwd"] = cfg.get('ConnectCfg', 'BmcUserpassword')
            config_ini_info['sysid'] = cfg.get('ConnectCfg', 'SystemId')
            try:
                config_ini_info['auth'] = cfg.get('ConnectCfg', 'Auth')
            except:
                config_ini_info['auth'] = DEFAULT_AUTH
            try:
                config_ini_info['cafile'] = cfg.get('ConnectCfg', 'Cafile')
            except:
                config_ini_info['cafile'] = DEFAULT_CAFILE
            try:
                config_ini_info['timeout'] = int(cfg.get('ConnectCfg', 'Timeout'))
            except:
                config_ini_info['timeout'] = DEFAULT_TIMEOUT
    except:
        traceback.print_exc()
        sys.stderr.write("Please check the file path is correct")
        sys.exit(1)
    return config_ini_info


def create_common_parameter_list(description_string="This tool can be used to perform system management via Redfish.", prog_string=None, example_string=None):
    """Add common parameter"""
    # Set prog and description
    if not description_string.endswith('.'):
        description_string = description_string + '.'
    description_fullstring = description_string + " BMC connect information (ip/username/password) is needed. Set them by command line -i,-u,-p or using configuration file (default config.ini)."
    if prog_string and example_string:
        argget = argparse.ArgumentParser(prog=prog_string, epilog=example_string, description=description_fullstring)
    elif prog_string:
        argget = argparse.ArgumentParser(prog=prog_string, description=description_fullstring)
    elif example_string:
        argget = argparse.ArgumentParser(epilog=example_string, description=description_fullstring)
    else:
        argget = argparse.ArgumentParser(description=description_fullstring)
    
    # Add connect parameter
    argget.add_argument('-c', '--config', type=str, default=DEFAULT_CONFIG_FILE, help=('Configuration file(may be overrided by parameters from command line)'))
    argget.add_argument('-i', '--ip', type=str, help=('BMC IP address'))
    argget.add_argument('-u', '--user', type=str, help='BMC user name')
    argget.add_argument('-p', '--passwd', type=str, help='BMC user password')
    argget.add_argument('-s', '--sysid', type=str, default=None, help='ComputerSystem instance id(None: first instance, All: all instances)')
    argget.add_argument('-a', '--auth', type=str, default=None, choices=['session', 'basic'], help='Authentication mode(session or basic), the default is session')
    argget.add_argument('-f', '--cafile', type=str, default=None, help='Specify the security certificate file for SSL connections')
    argget.add_argument('-t', '--timeout', type=int, help='Specify timeout seconds value for BMC redfish accessing. If not set, default value is 30 seconds')
    
    return argget


def parse_parameter(args):
    """parse parameter  
    :args: argparse namespace
    :type args: class 
    """
    config_ini_info = {}
    # Get configuration file info
    config_file = args.config
    config_ini_info = read_config(config_file)

    # Get command line parameter info
    parameter_info = {}
    if args.ip is not None:
        parameter_info["ip"] = args.ip
    if args.user is not None:
        parameter_info["user"] = args.user
    if args.passwd is not None:
        parameter_info["passwd"] = args.passwd
    if args.sysid is not None:
        parameter_info["sysid"] = args.sysid
    if args.auth is not None:
        parameter_info["auth"] = args.auth
    if args.cafile is not None:
        parameter_info["cafile"] = args.cafile
    if args.timeout is not None:
        parameter_info["timeout"] = args.timeout

    # Use parameters from command line to overrided Configuration file
    for key in parameter_info:
        if parameter_info[key]:
            config_ini_info[key] = parameter_info[key]
    if "sysid" not in config_ini_info:
        config_ini_info["sysid"] = DEFAULT_SYSTEM_ID

    # Check auth
    if config_ini_info["auth"] not in [DEFAULT_AUTH, 'basic']:
        config_ini_info["auth"] = DEFAULT_AUTH

    # Set global variables
    global g_AUTH
    g_AUTH = config_ini_info["auth"]
    global g_CAFILE
    g_CAFILE = config_ini_info["cafile"]
    global g_timeout
    g_timeout = config_ini_info["timeout"]

    # Check connect information
    if not config_ini_info['ip'] or not config_ini_info['user'] or not config_ini_info['passwd']:
        sys.stderr.write("BMC connect information (ip/username/password) is needed. Please provide them by command line -i,-u,-p or configuration file (default config.ini).")
        sys.exit(1)
        
    # Check cafile exist or not
    if g_CAFILE is not None and g_CAFILE != "" and not os.path.exists(g_CAFILE):
        sys.stderr.write("Specified certificate file %s does not exist." % (g_CAFILE))
        sys.exit(1)
        
    return config_ini_info


def flush(percent):
    list = ['|', '\\', '-', '/']
    for i in list:
        sys.stdout.write(' ' * FLUSH_BUFFER_SIZE + '\r')
        sys.stdout.flush()
        sys.stdout.write(i + (('          PercentComplete: %d' %percent) if percent > 0 else '') + '\r')
        sys.stdout.flush()
        time.sleep(FLUSH_SLEEP_INTERVAL)


def task_monitor(REDFISH_OBJ, task_uri):
    """Monitor task status"""
    RUNNING_TASK_STATE = RUNNING_TASK_STATES
    END_TASK_STATE = END_TASK_STATES
    current_state = ""
    messages = []
    percent = 0

    while True:
        response_task_uri = REDFISH_OBJ.get(task_uri, None)
        if response_task_uri.status == HTTP_OK:
            task_state = response_task_uri.dict["TaskState"]
            if 'Messages' in response_task_uri.dict:
                messages = response_task_uri.dict['Messages']
            if 'PercentComplete' in response_task_uri.dict:
                percent = response_task_uri.dict['PercentComplete']
            if task_state in RUNNING_TASK_STATE:
                if task_state != current_state:
                    current_state = task_state
                    print('Task state is %s, wait a minute' % current_state)
                    continue
                else:
                    flush(percent)
            elif task_state.startswith("Downloading"):
                sys.stdout.write(' ' * FLUSH_BUFFER_SIZE + '\r')
                sys.stdout.flush()
                sys.stdout.write(task_state + '\r')
                sys.stdout.flush()
                continue
            elif task_state.startswith("Update"):
                sys.stdout.write(' ' * FLUSH_BUFFER_SIZE + '\r')
                sys.stdout.flush()
                sys.stdout.write(task_state + '\r')
                sys.stdout.flush()
                continue
            elif task_state in END_TASK_STATE:
                sys.stdout.write(' ' * FLUSH_BUFFER_SIZE + '\r')
                sys.stdout.flush()
                print("End of the task")
                result = {'ret': True, 'task_state': task_state,
                          'msg': ' Messages: %s' % str(messages) if messages != [] else ''}
                return result
            else:
                result = {'ret': False, 'task_state': task_state}
                result['msg'] = ('Unknown TaskState %s. ' % task_state) + 'Task Not conforming to Schema Specification. ' + (
                                    'Messages: %s' % str(messages) if messages != [] else '')
                return result
        else:
            task_state = None
            if response_task_uri.status == HTTP_UNAUTHORIZED:
                task_state = HTTP_UNAUTHORIZED
            message = get_extended_error(response_task_uri)
            result = {'ret': False, 'task_state': task_state,
                      'msg': "Url '%s' response Error code %s, \nError message :%s" % (
                          task_uri, response_task_uri.status, message)}
            return result