from database import Database
from inputs import Inputs


class insulation_coordination_service:


    def __init__(self):
        self.db = Database()
        self.creepage =0
        self.req_clearance_dist_iso = 0
        self.req_clearance_dist_op = 0
        self.clearance = 0

    def insulation_coordination(self, electrical_inputs):
        connection = self.db.connect()
        cur = connection.cursor()
        print("IN insulation coordination calculations")
        rated_impulse_withstand_voltage ="rated_impulse_withstand_voltage_OV2" if electrical_inputs['over_voltage_category'] == 'OV2' else "rated_impulse_withstand_voltage_OV3"


        max_operating_voltage_op = float(electrical_inputs['max_operating_voltage'] / 1000) if electrical_inputs['max_operating_voltage'] != 'Not given' else 'Not given'
        print("Hello..")
        cur.execute(f'select rated_insulation_voltage_upto from {rated_impulse_withstand_voltage} where OV_selected_insulation_voltage = %s', (electrical_inputs['isolation_test_voltage'],))
        ans = cur.fetchone()
        print("ans",ans)
        Rated_Insulation_Voltage_iso = ans[0] if ans is not None else 0

        print(Rated_Insulation_Voltage_iso)
        max_operating_voltage_iso = Rated_Insulation_Voltage_iso if Rated_Insulation_Voltage_iso == cur.execute( 'select PD4A from creepage where material_group=%s', (electrical_inputs['material_group'],)) else round(float(Rated_Insulation_Voltage_iso / (1000 * 1.2)),2)

        Rated_Insulation_Voltage_op = 'NA' if max_operating_voltage_op == 'Not given' else int(
            (1.2 if electrical_inputs['isolation_test_voltage'] == 'Not given' else 1) * max_operating_voltage_op * 1000 - 1)
        print("Rated_Insulation_Voltage_iso",Rated_Insulation_Voltage_iso)
        print("Rated_Insulation_Voltage_op",Rated_Insulation_Voltage_op)
        _ = cur.fetchall()
        query = f"""
        SELECT CASE 
            WHEN %s = 'OV1' THEN OV1
            WHEN %s = 'OV2' THEN OV2
            WHEN %s = 'OV3' THEN OV3
            WHEN %s = 'OV4' THEN OV4
            ELSE 0 
        END
        FROM {rated_impulse_withstand_voltage}
        WHERE OV_selected_insulation_voltage = %s
        """

        params = (
            electrical_inputs['over_voltage_category'],
            electrical_inputs['over_voltage_category'],
            electrical_inputs['over_voltage_category'],
            electrical_inputs['over_voltage_category'],
            electrical_inputs['isolation_test_voltage']
        )

        cur.execute(query, params)
        result = cur.fetchone()
        select_ov_for_rated_impulse_voltage_op = result[0] if result else 0
        Rated_Impulse_Voltage_op = 'NA' if max_operating_voltage_op == 'Not given' else select_ov_for_rated_impulse_voltage_op
        print("Rated_Impulse_Voltage_op",Rated_Impulse_Voltage_op)


        cur.execute(f"select CASE when %s = 'OV1' then OV1 when %s = 'OV2' then OV2 when %s = 'OV3' \
        then OV3 when %s = 'OV4' then OV4 else 0 end from {rated_impulse_withstand_voltage} \
        where rated_insulation_voltage_upto=%s", (electrical_inputs['over_voltage_category'], electrical_inputs['over_voltage_category'],
        electrical_inputs['over_voltage_category'], electrical_inputs['over_voltage_category'], Rated_Insulation_Voltage_iso,))
        ans = cur.fetchone()
        Rated_Impulse_Voltage_iso = ans[0] if ans is not None else 0

        if Rated_Impulse_Voltage_op == 'Not Recommended':
            clearence_Dist_based_on_impulse_voltage_op = Rated_Impulse_Voltage_op
        else:
            query = """
            SELECT CASE 
                WHEN %s = 'PD1' THEN PD1
                WHEN %s = 'PD2' THEN PD2
                WHEN %s = 'PD3' THEN PD3
                WHEN %s = 'PD3A' THEN PD3A
                WHEN %s = 'PD4' THEN PD4
                WHEN %s = 'PD4A' THEN PD4A
                ELSE 0
            END
            FROM clearances
            WHERE rated_impulse_insulation_voltage = %s
            """

            params = (
                electrical_inputs['pollution_degree'],
                electrical_inputs['pollution_degree'],
                electrical_inputs['pollution_degree'],
                electrical_inputs['pollution_degree'],
                electrical_inputs['pollution_degree'],
                electrical_inputs['pollution_degree'],
                Rated_Impulse_Voltage_op
            )

            cur.execute(query, params)
            result = cur.fetchone()
            clearence_Dist_based_on_impulse_voltage_op = result[0] if result else 0

        query_clearance_iso = """
        SELECT CASE
            WHEN %s = 'PD1'  THEN PD1
            WHEN %s = 'PD2'  THEN PD2
            WHEN %s = 'PD3'  THEN PD3
            WHEN %s = 'PD3A' THEN PD3A
            WHEN %s = 'PD4'  THEN PD4
            WHEN %s = 'PD4A' THEN PD4A
            ELSE 0
        END
        FROM clearances
        WHERE rated_impulse_insulation_voltage = %s
        """
        params_clearance_iso = (
            electrical_inputs['pollution_degree'],
            electrical_inputs['pollution_degree'],
            electrical_inputs['pollution_degree'],
            electrical_inputs['pollution_degree'],
            electrical_inputs['pollution_degree'],
            electrical_inputs['pollution_degree'],
            Rated_Impulse_Voltage_iso
        )
        cur.execute(query_clearance_iso, params_clearance_iso)
        row = cur.fetchone()
        clearence_Dist_based_on_impulse_voltage_iso = row[0] if row else 0
        print("Rated_Impulse_Voltage_iso",Rated_Impulse_Voltage_iso)
        print("clearence_Dist_based_on_impulse_voltage_iso", clearence_Dist_based_on_impulse_voltage_iso)

        # 2️⃣ Creepage Distance Based on Insulation Voltage (OP)
        query_creepage_op = """
        SELECT CASE
            WHEN %s = 'PD1'  THEN PD1
            WHEN %s = 'PD2'  THEN PD2
            WHEN %s = 'PD3'  THEN PD3
            WHEN %s = 'PD3A' THEN PD3A
            WHEN %s = 'PD4'  THEN PD4
            WHEN %s = 'PD4A' THEN PD4A
            ELSE 0
        END
        FROM creepage
        WHERE material_group = %s
        """
        params_creepage_op = (
            electrical_inputs['pollution_degree'],
            electrical_inputs['pollution_degree'],
            electrical_inputs['pollution_degree'],
            electrical_inputs['pollution_degree'],
            electrical_inputs['pollution_degree'],
            electrical_inputs['pollution_degree'],
            electrical_inputs['material_group']
        )
        cur.execute(query_creepage_op, params_creepage_op)
        creepage_value_op = cur.fetchone()[0]

        if max_operating_voltage_op == 'Not given':
            Creepage_Dist_based_on_insulation_voltage_op = Rated_Impulse_Voltage_op
        elif creepage_value_op == 0.0:
            Creepage_Dist_based_on_insulation_voltage_op = 0
        else:
            Creepage_Dist_based_on_insulation_voltage_op = creepage_value_op*(Rated_Insulation_Voltage_op+1)/1000





        # 3️⃣ Creepage Distance Based on Insulation Voltage (ISO)
        query_creepage_iso = query_creepage_op  # same query as OP
        params_creepage_iso = (
            electrical_inputs['pollution_degree'],
            electrical_inputs['pollution_degree'],
            electrical_inputs['pollution_degree'],
            electrical_inputs['pollution_degree'],
            electrical_inputs['pollution_degree'],
            electrical_inputs['pollution_degree'],
            electrical_inputs['material_group']
        )
        cur.execute(query_creepage_iso, params_creepage_iso)
        creepage_value_iso = cur.fetchone()[0]

        if max_operating_voltage_iso in ('NA', 'Not Recommended'):
            Creepage_Dist_based_on_insulation_voltage_iso = max_operating_voltage_iso
        elif creepage_value_iso == 0.0:
            Creepage_Dist_based_on_insulation_voltage_iso = 0
        else:
            Creepage_Dist_based_on_insulation_voltage_iso = creepage_value_iso*(Rated_Insulation_Voltage_iso+1)/1000



        cur.execute(
            "SELECT groove_dimensions FROM grooves WHERE pollution_degree = %s",
            (electrical_inputs['pollution_degree'],)
        )
        row = cur.fetchone()
        Min_groove_dimension_based_on_environment = row[0] if row else None

        req_clearance_dist_op = Rated_Impulse_Voltage_op if (Rated_Impulse_Voltage_op == 'NA' or Rated_Impulse_Voltage_op == 'Not Recommended') else max(
            clearence_Dist_based_on_impulse_voltage_op, Min_groove_dimension_based_on_environment)

        req_clearance_dist_iso = Rated_Insulation_Voltage_iso if (Rated_Insulation_Voltage_iso == 'NA' or Rated_Insulation_Voltage_iso == 'Not Recommended') else max(
            clearence_Dist_based_on_impulse_voltage_iso, Min_groove_dimension_based_on_environment)
        print(Min_groove_dimension_based_on_environment)

        req_Creepage_dist_op = Rated_Impulse_Voltage_op if (Rated_Impulse_Voltage_op == 'NA' or Rated_Impulse_Voltage_op == 'Not Recommended') else max(
            clearence_Dist_based_on_impulse_voltage_op, Min_groove_dimension_based_on_environment,Creepage_Dist_based_on_insulation_voltage_op )

        req_Creepage_dist_iso = Rated_Insulation_Voltage_iso if (Rated_Insulation_Voltage_iso == 'NA' or Rated_Insulation_Voltage_iso == 'Not Recommended') else max(
            Creepage_Dist_based_on_insulation_voltage_iso, Min_groove_dimension_based_on_environment, clearence_Dist_based_on_impulse_voltage_iso)
        print(req_Creepage_dist_op)
        print(req_Creepage_dist_iso)
        connection.commit()
        connection.close()
        creepage = max(req_Creepage_dist_iso, req_Creepage_dist_op) if req_Creepage_dist_op != 'NA' else req_Creepage_dist_iso
        clearance = max(req_clearance_dist_iso, req_clearance_dist_op) if req_clearance_dist_op != 'NA' else req_clearance_dist_iso
        self.creepage = creepage
        self.req_clearance_dist_iso = req_clearance_dist_iso
        self.req_clearance_dist_op = req_clearance_dist_op
        self.clearance = clearance
        print(creepage, " ", req_clearance_dist_iso, " ", req_clearance_dist_op, " ", clearance)

# f = insulation_coordination_service()
# electrical_inputs = Inputs().electrical_inputs()
# f.insulation_coordination(electrical_inputs)


