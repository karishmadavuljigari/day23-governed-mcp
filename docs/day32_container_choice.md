\# Day 32 — Managed Containers vs Kubernetes Choice Memo



\## Objective



Compare managed container services and Kubernetes to identify the appropriate deployment approach for an organization.



\## Option 1: Managed Container Services



Examples: Azure Container Apps and AWS App Runner.



\### Advantages

\- Cloud provider manages most underlying infrastructure.

\- Less operational effort than managing a Kubernetes cluster.

\- Supports container deployment and scaling.

\- Suitable for APIs, background workers and microservices.

\- Allows development teams to focus more on application functionality.



\### Limitations

\- Less control over the underlying orchestration environment.

\- Platform-specific features may create vendor dependency.

\- Advanced networking and orchestration requirements may be limited.



\## Option 2: Kubernetes



Examples: Azure Kubernetes Service (AKS), Amazon EKS and self-managed Kubernetes.



\### Advantages

\- Detailed control over application deployment and orchestration.

\- Supports complex microservice architectures.

\- Provides advanced networking, scheduling and scaling capabilities.

\- Offers portability across Kubernetes-compatible environments.

\- Supports advanced deployment strategies and workload management.



\### Limitations

\- Requires Kubernetes knowledge and operational expertise.

\- Cluster configuration, security and monitoring require attention.

\- More operational complexity than a managed container application platform.



\## Recommendation



For a small application that exposes APIs and runs a limited number of containers, a managed container service is generally sufficient. It reduces infrastructure-management responsibilities.



Kubernetes is worth considering when an organization needs advanced orchestration, complex networking, fine-grained workload control, multiple services, or standardized container management across environments.



For the Day 23 Governed MCP application, Azure Container Apps would be a reasonable managed deployment choice for a straightforward API workload. Kubernetes provides more control and is useful when the application becomes part of a larger platform with multiple workloads and operational requirements.



\## Day 32 implementation status



\- Docker image built successfully.

\- Application deployed to Docker Desktop Kubernetes.

\- Kubernetes Deployment, Service, probes, resource settings and Secrets configured.

\- Rollout and rollback rehearsal completed.

\- Azure Container Apps deployment was not performed, following the panel's instruction.



\## Conclusion



The choice depends on application complexity, operational expertise, control requirements and scalability needs. Organizations should avoid choosing Kubernetes when a simpler managed container service meets their requirements.
