import os
from decimal import Decimal
import csv

"""Load dataset from a text file and perform basic preprocessing."""
def load_and_preprocess_data(file_path):
    # Load dataset
    with open(file_path, 'r') as file:
        data = file.readlines()

    # Validation: Ensure data is not empty
    if not data:
        raise ValueError("The dataset is empty.")

    errors = []
    logs = []
    suplementary_info = {}
    data_line_index = 0
    DateA = ""
    SerieA = ""
    SerieB = ""
    Type = ""
    CustomerId = ""
    CustomerName = ""
    DateB = ""
    Total = 0.0
    SerieC = ""
    dict_type_sunat = {'0': 'Doc.trib.no.dom.sin.ruc', '1': 'DNI','4': 'Carnet de Extranjería', '6': 'RUC','7': 'Pasaporte', 'A': 'Cédula Diplomática de Identidad'}

    # DateA = campo1;
    # SerieA = campo2;
    # SerieB = campo3;
    # Type = campo4;
    # CustomerId = campo5;
    # CustomerName = campo6;
    # DateB = campo7;
    # Total = campo8;
    # SerieC = campo9;
    dict_unique = {}
    for line in data:
        data_line_index += 1
        col = line.split('|')
        if not line.strip():
            errors.append(f"Empty line found at line {data_line_index}.")
        
        if len(col) != 10:
            # continue
            errors.append(f"Line does not have 10 fields at line {data_line_index}: {line.strip()}")

        col_dateA = col[0].strip()
        col_serieA = col[1].strip()
        col_serieB = col[2].strip()
        col_type = col[3].strip()
        col_customerId = col[4].strip()
        col_customerName = col[5].strip()
        col_dateB = col[6].strip()
        col_amount = col[7].strip()
        col_serieC = col[8].strip()
        amount_format = 0
        customerName_formatSpanish = col_customerName.encode('utf-8').decode('utf-8').strip()
        try:
            amount_format = Decimal(col_amount)
            amount_format = round(amount_format, 2)
        except ValueError:
            errors.append(f"Invalid amount value at line {data_line_index}: {col_amount}")
        
        if col_type not in ['0','1', '4', '6', '7', 'A']:
            errors.append(f"Invalid type value at line {data_line_index}: {col_type}")
        
        if col_type == '6' and len(col_customerId) != 11:
            errors.append(f"CustomerId length invalid for type 6 at line {data_line_index}: {col_customerId}")

        if col_type == '7' and len(col_customerId) != 11:
            errors.append(f"CustomerId length invalid for type 7 at line {data_line_index}: {col_customerId}")
        
        if col_type == '1' and len(col_customerId) != 8:
            errors.append(f"CustomerId length invalid for type 1 at line {data_line_index}: {col_customerId}")

        

        # Add index to each line for traceability
        data[data_line_index - 1] = f"{data_line_index}|{col_dateA}|{col_serieA}|{col_serieB}|{col_type}|{col_customerId}|{customerName_formatSpanish}|{col_dateB}|{amount_format}|{col_serieC}"
        key = f"{col_dateA}|{col_serieA}|{col_serieB}|{col_type}|{col_customerId}"
        if key in dict_unique:
            dict_unique[key] += amount_format
            print(f"Duplicate found at line {data_line_index}: {key}, updated amount: {dict_unique[key]}")
            logs.append(f"Duplicate found at line {data_line_index}: {key}, updated amount: {dict_unique[key]}")
        else:
            dict_unique[key] = amount_format
            print(f"Unique entry added at line {data_line_index}: {key}, amount: {dict_unique[key]}")
            logs.append(f"Unique entry added at line {data_line_index}: {key}, amount: {dict_unique[key]}")
            suplementary_info[key] = f"{customerName_formatSpanish}|{col_dateB}|{col_serieC}"
    # if errors:
    #     raise ValueError(f"{len(errors)} Errors found in dataset:\n" + "\n".join(errors))
    data_processed = []
    print("Processing unique entries for final output...")
    for line in dict_unique:
        amount_value = dict_unique[line]
        customer_info = suplementary_info[line]
        customer_info_split = customer_info.strip().split('|')
        customer_name = customer_info_split[0].strip()
        customer_name_spanish = customer_name.encode('utf-8').decode('utf-8')
        customer_dateB = customer_info_split[1].strip()
        customer_serieC = customer_info_split[2].strip()
        data_processed.append(f"{line}|{customer_name_spanish}|{customer_dateB}|{amount_value}|{customer_serieC}|")
        print(f"Processed line: {line}|{customer_name_spanish}|{customer_dateB}|{amount_value}|{customer_serieC}|")
        logs.append(f"Processed line: {line}|{customer_name_spanish}|{customer_dateB}|{amount_value}|{customer_serieC}|")
    
    # return data
    return dict_unique , errors , logs , suplementary_info, data_processed
    # Basic preprocessing: strip whitespace and convert to lowercase
    # processed_data = [line.strip().lower() for line in data if line.strip()]
    # return processed_data

def unique_list(input_list):
    seen = set()
    unique = []
    for item in input_list:
        if item not in seen:
            unique.append(item)
            seen.add(item)
    return unique

def convert_to_csv(data, output_file):
    with open(output_file, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        for line in data:
            # Write each line (key and value) to the CSV
            key_parts = line.split('|')
            value_part = data[line]
            key_parts.append(str(value_part))
            # key_parts.append('1|')  # Append currency
            writer.writerow(key_parts)

def save_errors(errors, error_file):
    with open(error_file, 'w') as file:
        for error in errors:
            file.write(error + '\n')

def save_log(logs, log_file):
    with open(log_file, 'w') as file:
        for log in logs:
            file.write(log + '\n')
            
def save_data_processed(data_processed, output_file):
    with open(output_file, 'w') as file:
        for line in data_processed:
            file.write(line + '\n')

if __name__ == "__main__":
    file_path = os.path.join('data', 'sample.txt')
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"The file {file_path} does not exist.")
    # file_path = os.path.join('data', 'sample.txt')
    print(f"Loading data from {file_path}...")
    data, errors, logs, suplementary_info, data_processed = load_and_preprocess_data(file_path)
    print(f"Loaded {len(data)} lines of data.")
    # for line in data[:5]:  # Print first 5 lines as a sample
    #     print(line)
    output_file = os.path.join('data', 'output.csv')
    convert_to_csv(data, output_file)
    print(f"Data has been written to {output_file}.")
    if errors:
        error_file = os.path.join('data', 'errors.txt')
        save_errors(errors, error_file)
        print(f"{len(errors)} errors found. Details have been written to {error_file}.")
    else:
        print("No errors found in the dataset.")

    if logs:
        log_file = os.path.join('data', 'process_log.txt')
        save_log(logs, log_file)
        print(f"Process logs have been written to {log_file}.")
    else:
        print("No logs to record.")
    
    data_processed_file = os.path.join('data', 'data_processed.txt')
    save_data_processed(data_processed, data_processed_file)
    print(f"Processed data has been written to {data_processed_file}.")