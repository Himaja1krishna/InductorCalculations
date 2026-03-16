import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
import os

load_dotenv()


class Database:
    def __init__(self):
        self.host = os.getenv('DB_HOST', 'localhost')
        self.database = os.getenv('DB_NAME', 'inductor_specs')
        self.user = os.getenv('DB_USER', 'root')
        self.password = os.getenv('DB_PASSWORD', '')
        self.port = os.getenv('DB_PORT', '3306')
        self.connection = None
        self.consume_results = True

    def connect(self):
        """Establish database connection"""
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                database=self.database,
                user=self.user,
                password=self.password,
                port=self.port
            )
            return self.connection
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            return None

    def close(self):
        """Close database connection"""
        if self.connection and self.connection.is_connected():
            self.connection.close()

    def create_tables(self):
        """Create all required tables"""
        global cursor
        print("In create_tables")
        connection = self.connect()
        if connection:
            try:
                cursor = connection.cursor()

                cursor.execute("""CREATE TABLE IF NOT EXISTS users (
                                                id INT AUTO_INCREMENT PRIMARY KEY,
                                                username VARCHAR(255) unique NOT NULL,
                                                password VARCHAR(255) NOT NULL,
                                                created_at TIMESTAMP default CURRENT_TIMESTAMP,
                                                updated_at TIMESTAMP default CURRENT_TIMESTAMP)
                                """)
                cursor.execute("""CREATE TABLE IF NOT EXISTS electrical_inputs_repository (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    project_name VARCHAR(255) unique ,
                    inductance FLOAT ,
                    irms FLOAT ,
                    frequency INT ,
                    short_term_peak_current FLOAT ,
                    continuous_peak_current FLOAT ,
                    peak_to_peak_ripple_current FLOAT ,
                    max_operating_voltage INT ,
                    insulation_type VARCHAR(50) ,
                    isolation_test_voltage INT ,
                    termination_type VARCHAR(50) ,
                    lug_type VARCHAR(100) ,
                    over_voltage_category VARCHAR(10) ,
                    pollution_degree VARCHAR(10) ,
                    material_group VARCHAR(50) ,
                    corner_angle_code VARCHAR(50) ,
                    
                    strand_to_strand_gap float(10, 2),
                    turn_to_turn_gap float(10, 2),
                    gap_bet_layer_to_layer float(10, 2),
                    air_gap_location_limb float(10, 2),
                    end_turn_insulation_thickness float(10, 2),
                    Gap_Between_Bobbin_Core_width_Side float(10, 2),
                    Gap_Between_Bobbin_Core_depth_Side float(10, 2),
                    femm_loss float(10, 2),
                    femm_total_airgap_limb float(10, 2),
                    submission_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""")

                # Create manual_designs table
                cursor.execute("""CREATE TABLE IF NOT EXISTS thermal_inputs_repository (
                     id INT AUTO_INCREMENT PRIMARY KEY,
                     user_id INT NOT NULL,
                     project_name VARCHAR(255) UNIQUE NOT NULL,
                
                    air_flow FLOAT ,
                    max_allow_surface_temp INT ,
                    cooling_method VARCHAR(50) ,
                    mounting_arrangement VARCHAR(50) ,
                    air_flow_direction VARCHAR(50))""")

                cursor.execute("""CREATE TABLE IF NOT EXISTS variable_inputs_repository (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        user_id INT NOT NULL,
                        project_name VARCHAR(255) UNIQUE NOT NULL,
                        core VARCHAR(100) ,
                        conductor VARCHAR(100) ,
                        condInParallel_t float(10, 2),
                        condInParallel_w float(10, 2),
                        no_of_stacks float(10,2),
                        no_of_layers float(10,2),
                        flux_density float(10,2),
                        core_type VARCHAR(250) ,
                        series_parallel VARCHAR(250) ,
                        conductor_material VARCHAR(250) ,
                        split float(10,2)
                        );""")

                cursor.execute("""CREATE TABLE IF NOT EXISTS  insulation_coordination_values (
                                                    id INT PRIMARY KEY AUTO_INCREMENT,
                                                    user_id INT NOT NULL,
                                                    project_name VARCHAR(10) unique NOT NULL,
                                                    clearance float(10,4),
                                                    creepage float(10, 4),
                                                    req_clearance_dist_op float(10,4),
                                                    req_clearance_dist_iso float(10,4)
                                                        )
                                                    """)

                print("In Database file")
                cursor.execute("""CREATE TABLE IF NOT EXISTS rated_impulse_withstand_voltage_OV2 (
                                   OV_selected_insulation_voltage FLOAT(10,4) PRIMARY KEY,
                                   rated_insulation_voltage_from INTEGER,
                                   rated_insulation_voltage_upto INTEGER,
                               OV1 FLOAT(10,4),
                               OV2 FLOAT(10,4),
                               OV3 FLOAT(10,4),
                               OV4 FLOAT(10,4)
                             )
                              """)
                
                cursor.execute("""CREATE TABLE IF NOT EXISTS rated_impulse_withstand_voltage_OV3 (
                                                   OV_selected_insulation_voltage FLOAT(10,4) PRIMARY KEY,
                                                   rated_insulation_voltage_from INTEGER,
                                                   rated_insulation_voltage_upto INTEGER,
                                               OV1 FLOAT(10,4),
                                               OV2 FLOAT(10,4),
                                               OV3 FLOAT(10,4),
                                               OV4 FLOAT(10,4)
                                             )
                                              """)

                # print("Rated impulse withstand voltage inserted")




                cursor.execute("""create table if not exists clearances(
    rated_impulse_insulation_voltage float(10,4) primary key,
    PD1 float(10,4),
    PD2 float(10,4),
    PD3 float(10,4),
    PD3A float(10,4),
    PD4 float(10,4),
    PD4A float(10,4),
    PD4B float(10,4)
)
""")



                cursor.execute(""" CREATE TABLE IF NOT EXISTS creepage (
        material_group VARCHAR(10) PRIMARY KEY,
        PD1 FLOAT(10,4),
        PD2 FLOAT(10,4),
        PD3 FLOAT(10,4),
        PD3A FLOAT(10,4),
        PD4 FLOAT(10,4),
        PD4A FLOAT(10,4),
        PD4B FLOAT(10,4)
    )""")
                cursor.execute("""CREATE TABLE IF NOT EXISTS grooves (
               pollution_degree VARCHAR(10) PRIMARY KEY,
               groove_dimensions FLOAT(10,4))""")

                cursor.execute("""CREATE TABLE IF NOT EXISTS corner_angle ( 
                code int auto_increment primary key,
                part_no VARCHAR(10) not null,
                A_mm float(10, 4),
                B_mm float(10, 4),
                C_mm float(10, 4),
                D_mm float(10, 4),
                R1_mm float(10, 4))
                """)

                cursor.execute("""CREATE TABLE IF NOT EXISTS lugs (
                id int auto_increment primary key,
                lug_type VARCHAR(250) not null,
                description VARCHAR(250),
                length_mm VARCHAR(250),
                palm_length_mm float(10, 4),
                value float(10,4))""")
                
                cursor.execute("""CREATE TABLE IF NOT EXISTS thermal_natural (
                id int auto_increment primary key,
                mounting_type varchar(255) not null,
                NC_char_len_mm float(10, 4),
                NC_char_width_mm float(10, 4),
                R_char_len_mm float(10, 4),
                R_char_width_mm float(10, 4))""")

                cursor.execute("""CREATE TABLE IF NOT EXISTS thermal_forced_core (
                                id int auto_increment primary key,
                                mounting_direction varchar(255) not null,
                                NC_char_len_mm float(10, 4),
                                NC_char_width_mm float(10, 4),
                                FC_char_len_mm float(10, 4),
                                FC_char_width_mm float(10, 4),
                                char_len_NC_mm float(10, 4))""")

                cursor.execute("""CREATE TABLE IF NOT EXISTS thermal_forced_shell (
                                                id int auto_increment primary key,
                                                mounting_direction varchar(255) not null,
                                                NC_char_len_mm float(10, 4),
                                                NC_char_width_mm float(10, 4),
                                                FC_char_len_mm float(10, 4),
                                                FC_char_width_mm float(10, 4),
                                                char_len_NC_mm float(10, 4))""")
                
                


                cursor.execute("""CREATE TABLE IF NOT EXISTS without_ac_thermal_analysis (
                                id INT AUTO_INCREMENT PRIMARY KEY,
                                user_id int not null,
                                project_name VARCHAR(255) unique NOT NULL,
                                
                                total_heat_transfer float(10,4),
                                airflow_required float(10,4),
                                dissipation_utilization float(10,4))
                """)

                cursor.execute("""CREATE TABLE IF NOT EXISTS suggestions (
                                  id INT AUTO_INCREMENT PRIMARY KEY,
                                  user_id int not null,
                                  project_name VARCHAR(255) unique NOT NULL,
                                  suggestion_id int,
                                  no_of_turns int,
                                  Bmax float (10, 4),
                                  Rqd_window_height float(10,4))
                                  """)
                cursor.execute("""CREATE TABLE IF NOT EXISTS test_condition (
                                  id INT AUTO_INCREMENT PRIMARY KEY,
                                  user_id int not null,
                                  project_name VARCHAR(255) unique NOT NULL,
                                  max_flux_density float(10,4),
                                  window_height float(10,4),
                                  window_width float(10,4),
                                  thermal_dissipation float(10,4),
                                  aspect_ratio float(10,4),
                                  thermal_design float(10,4),
                                  final_condition float(10,4))""")

                cursor.execute("""CREATE TABLE IF NOT EXISTS energy_values (
                                                  id INT AUTO_INCREMENT PRIMARY KEY,
                                                  user_id int not null,
                                                  project_name VARCHAR(255) unique NOT NULL,
                                                  energy float(10,4),
                                                  energy_per_volume float(10,4),
                                                  energy_per_cost float(10,4),
                                                  energy_per_mass float(10,4),
                                                  target_cell float(10,4))""")

                cursor.execute("""CREATE TABLE IF NOT EXISTS femm_simulation_values (
                                                                  id INT AUTO_INCREMENT PRIMARY KEY,
                                                                  user_id int not null,
                                                                  project_name VARCHAR(255) unique NOT NULL,
                                                                  inductance float(10,4),
                                                                  adjusted_airgap float(10,4),
                                                                  femm_loss float(10,4),
                                                                  total_coil_losses float(10,4)
                                                                  )""")

                cursor.execute("""CREATE TABLE IF NOT EXISTS with_ac_thermal_analysis (
                                                id INT AUTO_INCREMENT PRIMARY KEY,
                                                user_id int not null,
                                                project_name VARCHAR(255) unique NOT NULL,

                                                total_heat_transfer float(10,4),
                                                airflow_required float(10,4),
                                                dissipation_utilization float(10,4))
                                """)

                cursor.execute("""CREATE TABLE IF NOT EXISTS core_loss (
                                                id INT AUTO_INCREMENT PRIMARY KEY,
                                                user_id int not null,
                                                project_name VARCHAR(255) unique NOT NULL,

                                                core_loss float(10,4) default 0,
                                                harmonic_data text)
                                """)





                cursor.execute("""CREATE TABLE IF NOT EXISTS design_calculations_repo (
                                id INT AUTO_INCREMENT PRIMARY KEY,
                                user_id int not null,
                                project_name VARCHAR(255) unique NOT NULL,
                                no_of_layers INT DEFAULT 0,
                                terminal_lug_length FLOAT DEFAULT 0,
                                window_utilization_factor FLOAT DEFAULT 0,
                                L_Ipk_Irms_per_volume FLOAT DEFAULT 0,
                                current_density FLOAT DEFAULT 0,
                                rdc_150c FLOAT DEFAULT 0,
                                coil_height FLOAT DEFAULT 0,
                                corner_dimension_per_side FLOAT DEFAULT 0,
                                flat_depth_surface_per_side FLOAT DEFAULT 0,
                                flat_width_surface_per_side FLOAT DEFAULT 0,
                                length_coil_femm FLOAT DEFAULT 0,
                                bobbin_plate_thickness FLOAT DEFAULT 0,
                                strand_wise_overall_conductor_thickness FLOAT DEFAULT 0,
                                strand_wise_overall_conductor_width FLOAT DEFAULT 0,
                                e_mm FLOAT DEFAULT 0,
                                b_mm FLOAT DEFAULT 0,
                                a_mm FLOAT DEFAULT 0,
                                allowed_max_flux_density FLOAT DEFAULT 0,
                                mass_without_clamps FLOAT DEFAULT 0,
                                cost_without_clamps FLOAT DEFAULT 0,
                                height_without_clamps FLOAT DEFAULT 0,
                                breadth_without_clamps FLOAT DEFAULT 0,
                                length_without_clamps FLOAT DEFAULT 0,
                                Bmax FLOAT DEFAULT 0,
                                total_coil_mass FLOAT DEFAULT 0,
                                total_coil_length FLOAT DEFAULT 0,
                                overall_typical_cond_area FLOAT DEFAULT 0,
                                overall_conductor_thickness FLOAT DEFAULT 0,
                                overall_conductor_width FLOAT DEFAULT 0,
                                d_mm FLOAT DEFAULT 0,
                                c_mm FLOAT DEFAULT 0,
                                core_area FLOAT DEFAULT 0,
                                core_stack FLOAT DEFAULT 0,
                                overall_core_width FLOAT DEFAULT 0,
                                core_mass_2 FLOAT DEFAULT 0,
                                total_mass FLOAT DEFAULT 0,
                                total_cost FLOAT DEFAULT 0,
                                total_height FLOAT DEFAULT 0,
                                total_breadth FLOAT DEFAULT 0,
                                total_length FLOAT DEFAULT 0,
                                wh_utilization FLOAT DEFAULT 0,
                                ww_utilization FLOAT DEFAULT 0,
                                minimum_gap_bw_coils FLOAT DEFAULT 0,
                                window_fitment_height_side FLOAT DEFAULT 0,
                                window_fitment_width_side FLOAT DEFAULT 0,
                                airgap_limb_location FLOAT DEFAULT 0,
                                turns INT DEFAULT 0,
                                dc_coil_loss_150c FLOAT DEFAULT 0
                               
                               
                            )""")

                connection.commit()
                print("All tables created successfully")
            except Error as e:
                print(f"Error creating tables: {e}")
                connection.rollback()
            finally:
                cursor.close()
                self.close()