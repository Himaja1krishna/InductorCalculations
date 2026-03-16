class variable_input_data_amorphous_1ph:
    def __init__(self, inputs_list, user_id):
        self.user_id = user_id
        self.core = inputs_list[0]
        self.cond = inputs_list[1]
        self.condInParallel_t = float(inputs_list[2])
        self.condInParallel_w = float(inputs_list[3])
        self.no_of_stacks = float(inputs_list[4])
        self.no_of_layers = float(inputs_list[5])
        self.flux_density = float(inputs_list[6])
        self.core_type = inputs_list[7]
        self.series_parallel = inputs_list[8]
        self.conducting_material = inputs_list[9]
        self.split = float(inputs_list[10])

