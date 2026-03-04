from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit import transpile
from qiskit.visualization import plot_histogram
import numpy as np
import matplotlib.pyplot as plt

#implementing Grover's algorithm for 4 qubits
key = '0100' #the key we want to find
num_qubits = 4
N = 2 ** num_qubits #number of possible basis states
num_iterations = np.pi / 4 * np.sqrt(N) #number of iterations for the algo

#Note: for a 4 qubit system, there are 16 possible basis states (from |0000> to |1111>).
#setup the quantum Circuit
qc = QuantumCircuit(4)
qubits = range(num_qubits)
qc.h(qubits) #apply Hadamard gates to all qubits (state preparation)


# first we define our modified gates
def solution_X(qc, key):
    for i in range(len(key)):
        indexed_key = key[len(key)-1-i] #we reverse the key since the qubits are indexed in reverse order
        if indexed_key == '0':
            qc.x(i)

def target_H(qc, key):
    qc.h(num_qubits-1)

def MCX(qc, key):
    control_qubits = [i for i in range(num_qubits-1)]
    target_qubit = num_qubits-1
    qc.mcx(control_qubits, target_qubit)

def oracle(qc, key):
    #apply our solution X gate
    solution_X(qc, key)
    #apply our target H gate
    target_H(qc, key)
    #apply our multi-controlled X gate
    MCX(qc, key)
    #apply our target H gate again
    target_H(qc, key)
    #apply our solution X gate again
    solution_X(qc, key)

def diffusion(qc):
    #apply Hadamard gates to all qubits
    qc.h(qubits)
    #apply X gates to all qubits
    qc.x(qubits)
    #apply target H gate
    target_H(qc, key)
    #apply multi-controlled X gate
    MCX(qc, key)
    #apply target H gate again
    target_H(qc, key)
    #apply X gates to all qubits
    qc.x(qubits)
    #apply Hadamard gates to all qubits
    qc.h(qubits)

#now we repeatedly apply the oracle and diffusion operator
for i in range(int(num_iterations)):
    oracle(qc, key)
    diffusion(qc)

qc.measure_all() #measure all qubits

    
simulator = AerSimulator()
compiled_circuit = transpile(qc, simulator)
job = simulator.run(compiled_circuit, shots=1000)
result = job.result()
counts = result.get_counts(compiled_circuit)
print(counts)

plot_histogram(counts)
plt.show()

#now we can repeat on real hardware
from dotenv import load_dotenv
import os
from qiskit_ibm_runtime import QiskitRuntimeService, Sampler
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager

load_dotenv() # Load environment variables from .env file
 
#save the account information for the IBM Quantum Platform.
QiskitRuntimeService.save_account(
    token=os.environ.get("IBM_KEY"), # Use the 44-character API_KEY you created and saved from the IBM Quantum Platform Home dashboard
    instance=os.environ.get("IBM_INSTANCE"), # Optional
    overwrite=True # Optional, overwrite saved account. Default: False
)

#initialize the service and get the least busy backend that is a real device
service = QiskitRuntimeService()
backend = service.least_busy(simulator=False, operational=True)

compiled_circuit = transpile(qc, backend)

pm = generate_preset_pass_manager(backend=backend, optimization_level=1)
isa_circuit = pm.run(compiled_circuit)

#the first two lines here run the job, the third line retreives the already completed job without running it again
# sampler = Sampler(backend)
# job = sampler.run([isa_circuit], shots=1000)
job = service.job('d6k7ficgmsgc73bvvg4g')
result = job.result()

#documentation from IBM Quantum Runtime:
# To get counts for a particular pub result, use
#
# pub_result = job_result[<idx>].data.<classical register>.get_counts()
#
# where <idx> is the index of the pub and <classical register> is the name of the classical register.
# You can use circuit.cregs to find the name of the classical registers.

#get probability distribution for the first (and only) circuit in the job

print(isa_circuit.cregs)
counts = result[0].data.meas.get_counts()
print(counts)

plot_histogram(counts)
plt.show()



 
