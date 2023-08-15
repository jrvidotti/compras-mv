import anvil.server
class nested_dict(dict):
    def set_value(self, path: str, value: any):
        path_keys = path.split(".")
        curr_item = self
        for i, key in enumerate(path_keys):
            if i < len(path_keys) - 1:
                if type(curr_item) == list:
                    curr_item = curr_item[int(key)]
                else:
                    curr_item.setdefault(key, {})
                    curr_item = curr_item[key]
            else:
                curr_item[key] = value
        return self

    def get_value(self, path):
        path_keys = path.split(".")
        curr_item = self
        for i, key in enumerate(path_keys):
            if i < len(path_keys) - 1:
                if type(curr_item) == list:
                    curr_item = curr_item[int(key)]
                else:
                    curr_item = curr_item.get(key, {})
            else:
                if type(curr_item) == list:
                    return curr_item[int(key)]
                else:
                    return curr_item.get(key, None)
        return None
