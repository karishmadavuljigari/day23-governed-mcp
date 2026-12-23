\# Day 32 — Kubernetes Rollback Proof



\## Objective



Practise updating a Kubernetes Deployment to a new image tag and rolling back to the previous revision.



\## Deployment



\- Deployment: `governed-data-mcp`

\- Namespace: `default`

\- Original image: `governed-data-mcp:day32`

\- Test image tag: `governed-data-mcp:day32-v2`

\- Replicas: 1



\## Rollout procedure



1\. Updated the Deployment image using:



&#x20;  `kubectl set image deployment/governed-data-mcp governed-data-mcp=governed-data-mcp:day32-v2`



2\. Checked the rollout:



&#x20;  `kubectl rollout status deployment/governed-data-mcp`



3\. Verified the updated image and revision using:



&#x20;  `kubectl describe deployment governed-data-mcp`



\## Rollback procedure



1\. Reverted to the previous Deployment revision:



&#x20;  `kubectl rollout undo deployment/governed-data-mcp`



2\. Checked the rollback:



&#x20;  `kubectl rollout status deployment/governed-data-mcp`



3\. Verified the Deployment image and revision again:



&#x20;  `kubectl describe deployment governed-data-mcp`



\## Observed result



\- The image tag changed to `day32-v2` during the rollout rehearsal.

\- Kubernetes successfully completed the rollout.

\- The rollback command completed successfully.

\- The Deployment returned to `governed-data-mcp:day32`.

\- Final status: 1 desired replica, 1 available replica, 0 unavailable replicas.

\- The Pod returned to Running and Ready status.



\## Important limitation



Both image tags refer to the same underlying Docker image ID. Therefore, this exercise verifies Kubernetes rollout and rollback mechanics, but does not demonstrate rollback between two different application-code versions.



\## Conclusion



The Kubernetes Deployment successfully completed an image-tag update and rollback. The application remained available after the rollback, and the final Deployment returned to its original image tag.
