###
#
# Lenovo Redfish examples - Get sessions information
#
# Copyright Notice:
#
# Copyright 2019 Lenovo Corporation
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


import sys
import redfish
import json
import traceback
import lenovo_utils as utils

def get_sessions(ip, login_account, login_password):
    """Get BMC inventory    
    :params ip: BMC IP address
    :type ip: string
    :params login_account: BMC user name
    :type login_account: string
    :params login_password: BMC user password
    :type login_password: string
    :returns: returns session list when succeeded or error message when failed
    """
    result = {}
    try:
        # Connect using the BMC address, account name, and password
        # Create a REDFISH object
        login_host = utils.HTTPS_PREFIX + ip
        REDFISH_OBJ = redfish.redfish_client(base_url=login_host, username=login_account, timeout=utils.g_timeout,
                                             password=login_password, default_prefix=utils.REDFISH_API_PREFIX, cafile=utils.g_CAFILE)
        # Login into the server and create a session
        REDFISH_OBJ.login(auth="basic")
    except:
        traceback.print_exc()
        result = {'ret': False, 'msg': "Please check the username, password, IP is correct\n"}
        return result

    session_list = []
    # Get ServiceRoot resource
    response_base_url = REDFISH_OBJ.get(utils.REDFISH_API_PREFIX, None)
    # Get response_update_service_url
    if response_base_url.status == utils.HTTP_OK:
        session_service_url = response_base_url.dict['SessionService'][utils.ODATA_ID]
    else:
        result = {'ret': False, 'msg': "response base url Error code %s" % response_base_url.status}
        REDFISH_OBJ.logout()
        return result

    response_session_service_url = REDFISH_OBJ.get(session_service_url, None)
    if response_session_service_url.status == utils.HTTP_OK:
        sessions_url = response_session_service_url.dict['Sessions'][utils.ODATA_ID]
        response_sessions_url = REDFISH_OBJ.get(sessions_url, None)
        if response_sessions_url.status == utils.HTTP_OK:
            for single_session in response_sessions_url.dict["Members"]:
                single_session_url = single_session[utils.ODATA_ID]
                response_single_session = REDFISH_OBJ.get(single_session_url, None)
                if response_single_session.status == utils.HTTP_OK:
                    session = {}
                    for property in ['Name', 'UserName', 'Description', 'Id']:
                        if property in response_single_session.dict:
                            session[property] = response_single_session.dict[property]
                    session_list.append(session)
                else:
                    result = {'ret': False,
                              'msg': "response single session Error code %s" % response_single_session.status}
                    REDFISH_OBJ.logout()
                    return result
        else:
            result = {'ret': False, 'msg': "response sessions url Error code %s" % response_sessions_url.status}
            REDFISH_OBJ.logout()
            return result
    else:
        result = {'ret': False, 'msg': "response session service_url Error code %s" % response_session_service_url.status}
        REDFISH_OBJ.logout()
        return result

    result['ret'] = True
    result['sessions_details'] = session_list

    try:
        REDFISH_OBJ.logout()
    except:
        pass
    return result


if __name__ == '__main__':
    # Get parameters from config.ini and/or command line
    argget = utils.create_common_parameter_list()
    args = argget.parse_args()
    parameter_info = utils.parse_parameter(args)
    
    # Get connection info from the parameters user specified
    ip = parameter_info['ip']
    login_account = parameter_info["user"]
    login_password = parameter_info["passwd"]
    
    # Get sessions information and check result
    result = get_sessions(ip, login_account, login_password)

    if result['ret'] is True:
        del result['ret']
        sys.stdout.write(json.dumps(result['sessions_details'], sort_keys=True, indent=2) + '\n')
    else:
        sys.stderr.write(result['msg'] + '\n')
        sys.exit(1)
